"""모델에 보여 줄 공통 정보와 응답 안의 임시 ID를 처리한다."""

import json
import re

from src.dialogue.atoms import ensure_atom
from src.dialogue.db import ROLES, InputError, encode
from src.formula.tree import FormatError

TABLE = {
    "people": "participants",
    "events": "events",
    "external": "external_facts",
    "targets": "targets",
}
PREFIX = {"people": "p", "events": "e", "external": "x", "targets": "t"}
EDIT_GROUP = {
    "participant": "people",
    "event": "events",
    "external": "external",
    "target": "targets",
}


def base_catalog(db):
    groups = {}
    for kind, table in TABLE.items():
        rows = {}
        for row in db.execute(f"SELECT * FROM {table} ORDER BY rowid"):
            record = dict(row)
            for key in ("aliases", "evidence"):
                if key in record:
                    record[key] = json.loads(record[key])
            for key in ("subject", "event"):
                if key + "_id" in record:
                    record[key] = record.pop(key + "_id")
            rows[record["id"]] = record
        groups[kind] = rows
    return groups


def effective_catalog(db, *, at_seq=None):
    groups = base_catalog(db)
    if at_seq is not None:
        for rows in groups.values():
            for key, record in list(rows.items()):
                evidence = record["evidence"]
                if evidence and any(
                    "message" in e and int(e["message"][1:]) > at_seq for e in evidence
                ):
                    del rows[key]
    for row in db.execute("SELECT * FROM user_edits ORDER BY edit_seq"):
        # 메시지 n을 검사할 때 쓴 이름표에는 n 처리 뒤의 편집이 없다.
        if at_seq is not None and row["after_seq"] >= at_seq:
            if row["operation"] == "add":
                groups[EDIT_GROUP[row["entity_kind"]]].pop(row["entity_id"], None)
            continue
        entity = groups[EDIT_GROUP[row["entity_kind"]]][row["entity_id"]]
        op = row["operation"]
        if op in ("rename", "set_aliases"):
            entity.update(json.loads(row["payload"]))
        elif op in ("exclude", "include"):
            entity["excluded"] = op == "exclude"
    return groups


def names_in(db):
    return {
        key: row["name"]
        for group in effective_catalog(db).values()
        for key, row in group.items()
        if "name" in row
    }


def next_id(kind, records):
    return PREFIX[kind] + str(1 + max((int(key[1:]) for key in records), default=0))


def named(records, names):
    wanted = set(names)
    return [
        r
        for r in records.values()
        if not r.get("excluded") and wanted.intersection([r["name"], *r.get("aliases", [])])
    ]


def register_speaker(groups, name, role, message):
    if not isinstance(name, str) or not name.strip() or role not in ROLES:
        raise InputError("화자 이름과 역할을 확인해 주세요")
    people = groups["people"]
    matches = named(people, [name])
    if len(matches) > 1:
        raise InputError("화자 이름 또는 역할이 등록된 참여자와 충돌합니다")
    if matches:
        person = matches[0]
        if person["role"] != role and not any("quote" in span for span in person["evidence"]):
            raise InputError("화자 역할이 등록된 참여자와 충돌합니다")
        return person["id"], None
    key = next_id("people", people)
    new = dict(
        id=key,
        name=name,
        aliases=[],
        role=role,
        evidence=[{"message": message, "field": "speaker"}],
    )
    people[key] = new
    return key, new


def is_external_fact(target, external):
    fact = external.get(target["subject"])
    return bool(
        fact
        and not fact.get("excluded")
        and (fact["predicate"], fact["event"]) == (target["predicate"], target["event"])
    )


def add_declaration(kind, fields, groups, path):
    """유효 목록과 대조해 기존 ID를 찾거나 최초 행을 만든다."""
    records = groups[kind]
    if kind == "targets":
        if is_external_fact(fields, groups["external"]):
            raise FormatError(path, "같은 외부 사실을 판정 대상으로 등록할 수 없습니다")
        matches = [
            r
            for r in records.values()
            if all(r[k] == fields[k] for k in ("subject", "predicate", "event"))
        ]
    else:
        names = [fields["name"], *fields.get("aliases", [])]
        if len(set(names)) != len(names):
            raise FormatError(path, "이름·별명이 겹칩니다")
        matches = named(records, names)
        if (
            kind == "external"
            and not matches
            and any(
                r.get("excluded")
                and set(names).intersection([r["name"], *r["aliases"]])
                and r["predicate"] == fields["predicate"]
                and r["event"] == fields["event"]
                for r in records.values()
            )
        ):
            raise FormatError(path, "사용자가 제외한 외부 사실입니다")
    if len(matches) > 1:
        raise FormatError(path, "같은 이름으로 가리킬 수 있는 항목이 여럿입니다")
    if matches:
        old = matches[0]
        if kind == "people" and not set(names) <= {old["name"], *old.get("aliases", [])}:
            raise FormatError(path, "새 이름 또는 별명이 기존 참여자와 겹칩니다")
        if kind == "external" and fields["name"] not in (old["name"], *old["aliases"]):
            raise FormatError(path, "호칭만으로 기존 외부 사실을 정할 수 없습니다")
        if old.get("excluded") or any(
            k in fields and fields[k] != old[k] for k in ("role", "predicate", "event")
        ):
            raise FormatError(path, "기존 선언과 충돌합니다")
        return old["id"], None
    key = next_id(kind, records)
    record = {"id": key, **fields}
    records[key] = record
    return key, record


def insert_entity(db, kind, record):
    fields = {}
    for k, v in record.items():
        column = k + "_id" if k in ("subject", "event") else k
        fields[column] = encode(v) if k in ("evidence", "aliases") else v
    columns = ", ".join(fields)
    values = ", ".join("?" for _ in fields)
    db.execute(f"INSERT INTO {TABLE[kind]} ({columns}) VALUES ({values})", tuple(fields.values()))
    if kind in ("targets", "external"):
        subject = record["id"] if kind == "external" else record["subject"]
        ensure_atom(db, subject, record["predicate"], record["event"], names_in(db))


def is_local_ref(value, kind):
    return re.fullmatch(r"@" + PREFIX[kind] + r"[1-9][0-9]*", value) is not None
