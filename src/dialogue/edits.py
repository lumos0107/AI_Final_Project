"""사용자 고침을 그때의 메시지 순번에 덧붙인다."""

import json

from src.dialogue.db import InputError, encode, transaction
from src.dialogue.entities import (
    EDIT_GROUP,
    add_declaration,
    effective_catalog,
    insert_entity,
    is_external_fact,
    named,
)
from src.dialogue.readers import SCHEMA
from src.dialogue.validation import shape
from src.formula.tree import FormatError, require_fields

DECLARATION = {"people": "person", "events": "event", "external": "external", "targets": "target"}


def edit_evidence(db, evidence):
    if not isinstance(evidence, list):
        raise InputError("사용자 근거 목록이 필요합니다")
    spans = []
    for i, citation in enumerate(evidence):
        path = f"evidence[{i}]"
        shape(citation, SCHEMA["$defs"]["quote"], path)
        msg = db.execute("SELECT text FROM messages WHERE id=?", (citation["message"],)).fetchone()
        if msg is None:
            raise InputError("사용자 고침이 아직 없는 메시지를 가리킵니다")
        text = msg["text"]
        quote = citation["quote"]
        pos = text.find(quote)
        if pos < 0 or text.find(quote, pos + 1) >= 0:
            raise InputError("사용자 고침의 인용 위치가 하나여야 합니다")
        spans.append({**citation, "start": pos, "end": pos + len(quote)})
    return spans


def add_user_entity(db, group, payload, groups, spans, edit_seq):
    spec = SCHEMA["$defs"][DECLARATION[group]]
    fields = {k: v for k, v in spec["properties"].items() if k not in ("ref", "evidence")}
    require_fields(payload, tuple(fields), "payload")
    for name, node in fields.items():
        shape(payload[name], node, "payload." + name)
    for name, kinds in (("event", ("events",)), ("subject", ("people", "external"))):
        ref = payload.get(name)
        if ref is not None and not any(
            ref in groups[k] and not groups[k][ref].get("excluded") for k in kinds
        ):
            raise InputError("사용자 고침의 대상 또는 사건 ID가 없습니다")
    key, new = add_declaration(
        group, {**payload, "evidence": spans or [{"edit_seq": edit_seq}]}, groups, "payload"
    )
    if new is None:
        raise InputError("이미 등록된 항목입니다")
    insert_entity(db, group, new)
    return key


def apply_user_edit(db, *, entity_kind, operation, payload, entity_id=None, evidence=None):
    group = EDIT_GROUP.get(entity_kind)
    if group is None or not isinstance(payload, dict):
        raise InputError("사용자 고침의 종류와 내용이 필요합니다")
    with transaction(db, write=True):
        after, seq = (
            db.execute("""SELECT last_seq,(SELECT coalesce(max(edit_seq),0)+1 FROM user_edits)
                                FROM dialogue_info""").fetchone()
        )
        groups = effective_catalog(db)
        spans = edit_evidence(db, [] if evidence is None else evidence)
        if operation == "add":
            key = add_user_entity(db, group, payload, groups, spans, seq)
            if entity_id is not None and key != entity_id:
                raise InputError("새 항목 ID가 순서와 다릅니다")
        else:
            key = entity_id
            current = groups[group].get(key)
            if current is None:
                raise InputError("고칠 ID가 없습니다")
            if operation in ("rename", "set_aliases"):
                name = "name" if operation == "rename" else "aliases"
                if name not in current:
                    raise InputError("이 항목에는 고칠 이름·별명 칸이 없습니다")
                require_fields(payload, (name,), "payload")
                shape(
                    payload[name],
                    SCHEMA["$defs"][DECLARATION[group]]["properties"][name],
                    "payload." + name,
                )
                changed = {**current, **payload}
                names = [changed["name"], *changed.get("aliases", [])]
                if len(set(names)) != len(names) or any(
                    r["id"] != key for r in named(groups[group], names)
                ):
                    raise InputError("이름·별명이 다른 항목과 겹칩니다")
            elif operation in ("exclude", "include") and group in ("targets", "external"):
                require_fields(payload, (), "payload")
                if (
                    operation == "include"
                    and group == "external"
                    and any(
                        r["id"] != key
                        for r in named(groups[group], [current["name"], *current["aliases"]])
                    )
                ):
                    raise InputError("같은 이름으로 등록된 외부 사실이 있습니다")
                if (
                    operation == "exclude"
                    and group == "external"
                    and any(
                        r["subject"] == key and not r.get("excluded")
                        for r in groups["targets"].values()
                    )
                ):
                    raise InputError("이 외부 사실을 참조하는 판정 대상이 있습니다")
                if (
                    operation == "include"
                    and group == "targets"
                    and groups["external"].get(current["subject"], {}).get("excluded")
                ):
                    raise InputError("대상의 주체가 제외되었습니다")
                if (
                    operation == "include"
                    and group == "targets"
                    and is_external_fact(current, groups["external"])
                ):
                    raise InputError("같은 외부 사실을 판정 대상에 포함할 수 없습니다")
            else:
                raise InputError("이 항목에 허용하지 않는 고침입니다")
        db.execute(
            "INSERT INTO user_edits VALUES (?,?,?,?,?,?,?)",
            (seq, after, entity_kind, key, operation, encode(payload), encode(spans)),
        )
    return key


def apply_recorded_edit(db, row):
    spans = json.loads(row["evidence"])
    evidence = [{k: s[k] for k in ("message", "quote")} for s in spans]
    try:
        return apply_user_edit(
            db,
            entity_kind=row["entity_kind"],
            entity_id=row["entity_id"],
            operation=row["operation"],
            payload=json.loads(row["payload"]),
            evidence=evidence,
        )
    except (FormatError, InputError) as error:
        raise InputError(f"저장한 사용자 고침 {row['edit_seq']}: {error}") from error
