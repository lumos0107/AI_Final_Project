"""메시지를 마감하기 전 DB 전체를 04 문서 13장의 번호로 검사한다."""

import json
from collections import Counter, defaultdict
from itertools import pairwise

from src.dialogue.atoms import atom_id
from src.dialogue.db import InputError
from src.dialogue.entities import EDIT_GROUP, TABLE
from src.dialogue.relations import correction_problem
from src.dialogue.sentence_store import contains
from src.dialogue.stored_tree import CountRuleError, inspect_formula
from src.formula.tree import FormatError, english_id


def require(condition, number, key, detail):
    if not condition:
        raise InputError(f"검사 {number} ({key}): {detail}")


def by_id(db, table):
    return {r["id"]: dict(r) for r in db.execute(f"SELECT rowid,* FROM {table} ORDER BY rowid")}


def valid_quote(span, messages):
    if not isinstance(span, dict) or not isinstance(span.get("message"), str):
        return False
    message = messages.get(span["message"])
    start, end = span.get("start"), span.get("end")
    return (
        message is not None
        and type(start) is int
        and type(end) is int
        and 0 <= start < end <= len(message["text"])
        and message["text"][start:end] == span.get("quote")
    )


def valid_evidence(span, messages, edit_ids):
    if not isinstance(span, dict):
        return False
    if set(span) == {"edit_seq"}:
        return type(span["edit_seq"]) is int and span["edit_seq"] in edit_ids
    if set(span) == {"message", "field"}:
        return (
            span["field"] == "speaker"
            and isinstance(span["message"], str)
            and span["message"] in messages
        )
    return set(span) == {"message", "quote", "start", "end"} and valid_quote(span, messages)


def check_references(db, messages, sentences, subjects, events, edit_ids):
    require(not db.execute("PRAGMA foreign_key_check").fetchone(), 1, "DB", "없는 행 참조")
    entity_ids = {
        kind: {r[0] for r in db.execute(f"SELECT id FROM {table}")} for kind, table in TABLE.items()
    }
    for table in (*TABLE.values(), "user_edits"):
        for row in db.execute(f"SELECT * FROM {table}"):
            key = row["edit_seq"] if table == "user_edits" else row["id"]
            if table == "user_edits":
                require(
                    row["entity_id"] in entity_ids.get(EDIT_GROUP.get(row["entity_kind"]), ()),
                    1,
                    key,
                    "사용자 고침의 대상이 없음",
                )
            if table == "targets":
                require(
                    row["subject_id"] is None or row["subject_id"] in subjects,
                    1,
                    key,
                    "없는 판정 주체",
                )
            for span in json.loads(row["evidence"]):
                require(
                    valid_evidence(span, messages, edit_ids),
                    1,
                    key,
                    "없는 근거",
                )
    for key, row in sentences.items():
        item = row["item"]
        refs = list(row["quotes"]) + item.get("evidence", [])
        anchors = [fill["from"] for fill in item.get("fills", [])]
        if item.get("relation"):
            anchors.append(item["relation"]["prior"])
        for a in anchors:
            require(a["sentence_id"] in sentences, 1, key, "없는 앞 문장")
        for q in refs + anchors:
            require(valid_quote(q, messages), 1, key, "원문 인용 위치가 다름")
        for fill in item.get("fills", []):
            anchor = fill["from"]
            require(
                contains(sentences[anchor["sentence_id"]]["quotes"], [anchor]),
                1,
                key,
                "채움 인용이 출처 문장 밖에 있음",
            )
        require(
            row["source_id"] in (None, "unknown") or row["source_id"] in subjects,
            1,
            key,
            "없는 원출처",
        )
        if item:
            require(
                item.get("speaker") in entity_ids["people"]
                and (item.get("source") in (None, "unknown") or item["source"] in subjects),
                1,
                key,
                "읽기 칸의 화자 또는 원출처가 없음",
            )
        for fact in item.get("results", []) + item.get("conditions", []):
            require(
                fact.get("subject") is None or fact["subject"] in subjects, 1, key, "없는 발언 주체"
            )
            require(fact.get("event") is None or fact["event"] in events, 1, key, "없는 발언 사건")


def check_message(db, message):
    messages = by_id(db, "messages")
    rows = by_id(db, "sentences")
    people = by_id(db, "participants")
    external = by_id(db, "external_facts")
    subjects = people.keys() | external.keys()
    events = by_id(db, "events")
    for row in rows.values():
        row["item"] = json.loads(row["read_item"]) if row["read_item"] else {}
        row["quotes"] = json.loads(row["spans"])
    check_references(
        db,
        messages,
        rows,
        subjects,
        events,
        {r[0] for r in db.execute("SELECT edit_seq FROM user_edits")},
    )
    seqs = sorted(m["seq"] for m in messages.values())
    require(
        seqs == list(range(1, message["seq"] + 1))
        and len(seqs) == db.execute("SELECT count(*) FROM messages").fetchone()[0],
        14,
        message["id"],
        "순번 중복 또는 빈 순번",
    )

    successors = Counter(r["replaced_id"] for r in rows.values() if r["replaced_id"])
    positions = check_origins(db, message, messages, rows)
    check_relations(db, messages, rows, positions, successors)
    check_states(rows, successors)
    check_atoms(db, rows, people, external, events)
    for key, r in rows.items():
        item = r["item"]
        if any(
            f.get("basis") == "unknown"
            for f in item.get("results", []) + item.get("conditions", [])
        ):
            require(
                r["status"] == "held"
                or r["status"] == "replaced"
                and r["hold_reason"]
                and not r["formula"],
                18,
                key,
                "금액 단위가 모르는 발언이 보류되지 않음",
            )


def check_origins(db, message, messages, rows):
    merges = defaultdict(list)
    for merged, _, source in db.execute("SELECT * FROM merge_sources ORDER BY merged_id,position"):
        merges[merged].append(source)
    # 문장 생성 순서와 원문 순번은 다르다. 다시 만든 잎의 위치는 원래 발언이다.
    positions = {}
    for key, r in rows.items():
        mid, parent, old = r["message_id"], r["parent_id"], r["replaced_id"]
        sources = merges[key]
        if r["status"] == "held":
            require(bool(r["quotes"]), 2, key, "보류 문장의 원문 구간이 비었습니다")
        match r["origin"]:
            case "message":
                valid = mid and not (parent or old or sources)
            case "split":
                valid = parent and not (mid or old or sources)
            case "merge":
                valid = old and not (mid or parent)
            case "rebuilt":
                valid = old and (mid, parent, sources, r["spans"], r["speaker_id"]) == (
                    rows[old]["message_id"],
                    rows[old]["parent_id"],
                    merges[old],
                    rows[old]["spans"],
                    rows[old]["speaker_id"],
                )
            case _:
                valid = False
        require(valid, 2, key, "출처와 원래 자리가 다름")
        deps = [v for v in (parent, old, *sources) if v]
        require(all(rows[v]["rowid"] < r["rowid"] for v in deps), 3, key, "뒤 문장에 의존함")
        positions[key] = (
            {mid}
            if mid
            else set().union(*(positions[v] for v in ([parent] if parent else sources)))
        )
        if r["origin"] == "merge" or sources:
            require(
                len(set(sources)) >= 2,
                13,
                key,
                "묶음에는 서로 다른 출처가 둘 이상 필요함",
            )
            require(
                all(rows[v]["speaker_id"] == r["speaker_id"] for v in sources),
                13,
                key,
                "묶음 출처의 화자가 다름",
            )
            ranges = [sorted(messages[m]["seq"] for m in positions[v]) for v in sources]
            require(
                all(first[-1] + 1 == second[0] for first, second in pairwise(ranges)),
                13,
                key,
                "묶음은 서로 다른 이웃 메시지에서 와야 함",
            )
            source_spans = [q for v in sources for q in rows[v]["quotes"]]
            require(
                contains(source_spans, r["quotes"])
                and all(
                    any(contains(rows[v]["quotes"], [q]) for q in r["quotes"]) for v in sources
                ),
                13,
                key,
                "묶음 인용이 출처에 맞지 않음",
            )
            if r["origin"] == "merge":
                require(old in sources, 2, key, "대체한 문장이 묶음 출처에 없음")
        if parent:
            require(
                all(contains(rows[parent]["quotes"], [q]) for q in r["quotes"]),
                12,
                key,
                "부모 범위 밖 조각",
            )
        if not parent:
            require(
                all(q["message"] in positions[key] for q in r["quotes"]),
                2,
                key,
                "원문 위치의 출처가 다름",
            )
        if r["origin"] == "message":
            require(
                r["created_seq"] == messages[mid]["seq"], 2, key, "생성 순번이 출처 메시지와 다름"
            )
        else:
            last_source = max(messages[m]["seq"] for m in positions[key])
            require(
                last_source <= r["created_seq"] <= message["seq"],
                3,
                key,
                "생성 순번이 원래 자리와 현재 메시지 사이를 벗어남",
            )
        if r["item"]:
            require(r["source_id"] == r["item"].get("source"), 11, key, "발언의 원출처가 다름")
        if r["hearsay"] or r["item"].get("hearsay"):
            who = {
                message["speaker_id"] if m == message["id"] else messages[m]["speaker_id"]
                for m in positions[key]
            }
            require(
                who == {r["speaker_id"]}
                and r["item"].get("speaker") == r["speaker_id"]
                and bool(r["hearsay"]) == r["item"].get("hearsay"),
                11,
                key,
                "전한 사람과 발언의 화자가 다름",
            )

    return positions


def check_relations(db, messages, rows, positions, successors):
    def seq(key):
        return max(messages[mid]["seq"] for mid in positions[key])

    links = defaultdict(set)
    for key, prior, field in db.execute("SELECT * FROM fills"):
        links[key].add((prior, field))
        require(not positions[prior].intersection(positions[key]), 16, key, "자기 메시지에서 채움")
        require(
            rows[prior]["rowid"] < rows[key]["rowid"]
            and rows[prior]["created_seq"] < rows[key]["created_seq"],
            3,
            key,
            "뒤 문장에서 채움",
        )
    for key, row in rows.items():
        if row["status"] != "split":
            expected = {
                (f["from"]["sentence_id"], f["field"]) for f in row["item"].get("fills", [])
            }
            require(links[key] == expected, 1, key, "채움 행과 발언의 인용이 다름")
    for key, prior in db.execute("SELECT * FROM corrections"):
        require(
            rows[prior]["rowid"] < rows[key]["rowid"] and seq(prior) < seq(key),
            3,
            key,
            "정정 순서가 다름",
        )
        item = rows[key]["item"]
        relation = item.get("relation")
        require(
            relation
            and relation["kind"] == "correct"
            and relation["prior"]["sentence_id"] == prior
            and contains(rows[prior]["quotes"], [relation["prior"]])
            and item.get("speaker") == rows[key]["speaker_id"]
            and not correction_problem(db, item, rows[prior], seq(key)),
            4,
            key,
            "정정 조건 위반",
        )
        require(not successors[prior], 5, prior, "정정된 문장에 대체 행이 있음")


def check_states(rows, successors):
    children = Counter(r["parent_id"] for r in rows.values() if r["parent_id"])
    for key, r in rows.items():
        status = r["status"]
        require(successors[key] <= 1, 5, key, "대체 행이 여럿")
        require(status != "new", 15, key, "마감되지 않은 새 문장")
        require(
            status not in ("split", "no_proposition", "held") or r["formula"] is None,
            7,
            key,
            "식이 붙을 수 없는 문장",
        )
        require(
            bool(successors[key]) == (status == "replaced")
            and bool(children[key]) == (status == "split")
            and status != "simple"
            and (status in ("held", "replaced") or r["hold_reason"] is None)
            and (status not in ("split", "no_proposition") or not r["simple_text"])
            and (status != "proposition" or r["simple_text"] and r["formula"])
            and (status != "held" or r["hold_reason"]),
            6,
            key,
            "상태에 필요한 내용 또는 관계가 다름",
        )


def check_atoms(db, rows, people, external, events):
    atoms = db.execute("SELECT * FROM atoms ORDER BY rowid").fetchall()
    meanings, ids = set(), set()
    for atom in atoms:
        key = atom["id"]
        meaning = (atom["subject_id"], atom["predicate"], atom["event_id"])
        try:
            english_id(key, "atoms.id")
        except FormatError as error:
            raise InputError(f"검사 9 ({key}): {error}") from error
        require(
            (meaning[0] is None or meaning[0] in people or meaning[0] in external)
            and bool(meaning[1].strip())
            and key == atom_id(*meaning)
            and key.isascii()
            and meaning not in meanings
            and key not in ids,
            9,
            key,
            "원자 주체·뜻 또는 Lean 이름이 잘못됨",
        )
        meanings.add(meaning)
        ids.add(key)
    links = defaultdict(set)
    for key, member in db.execute("SELECT * FROM sentence_atoms"):
        links[key].add(member)
    for key, r in rows.items():
        leaves, rules = set(), []
        if r["formula"] is not None:
            try:
                leaves, rules = inspect_formula(json.loads(r["formula"]))
            except json.JSONDecodeError as error:
                raise InputError(f"명제식 JSON 오류 ({key}): {error}") from error
            except FormatError as error:
                raise InputError(
                    f"검사 {17 if isinstance(error, CountRuleError) else 6} ({key}): {error}"
                ) from error
        require(leaves <= ids, 1, key, "나무에 없는 원자 ID")
        for rule in rules:
            require(
                rule["event"] is None or rule["event"] in events, 1, key, "인원 규칙의 사건이 없음"
            )
            require(
                rule["exclude_subject"] is None or rule["exclude_subject"] in people,
                1,
                key,
                "제외할 참여자가 없음",
            )
        if r["formula"] is not None:
            item = r["item"]
            conditions = (
                [] if item.get("condition_kind") == "even_if" else item.get("conditions", [])
            )
            results = item.get("results", [])
            ordered = (
                results + conditions
                if item.get("condition_kind") == "only_if"
                else conditions + results
            )
            exclusions = [
                None if f["include_speaker"] else r["speaker_id"]
                for f in ordered
                if f["kind"] in ("count", "quantified")
            ]
            require(
                [rule["exclude_subject"] for rule in rules] == exclusions,
                17,
                key,
                "인원 조건의 화자 포함 여부가 다름",
            )
        require(leaves == links[key], 8, key, "나무와 문장-원자 연결이 다름")
    for row in db.execute("SELECT id,subject_id,predicate,event_id FROM targets"):
        require(tuple(row)[1:] in meanings, 10, row["id"], "판정 대상에 원자가 없음")
    for key, fact in external.items():
        require(
            (key, fact["predicate"], fact["event_id"]) in meanings,
            10,
            key,
            "외부 사실에 원자가 없음",
        )
