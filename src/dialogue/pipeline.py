"""새 메시지의 문맥 읽기, 모델 호출, 결과 쓰기를 차례대로 진행한다."""

import json
from dataclasses import dataclass, field

from src.dialogue.db import InputError, encode, transaction
from src.dialogue.entities import TABLE, effective_catalog, insert_entity, register_speaker
from src.dialogue.readers import CallFailure, Request, context_ids
from src.dialogue.relations import apply_corrections, reprocess_sentences
from src.dialogue.sentence_store import make_sentences
from src.dialogue.validation import Checked, keep_missing_spans, validate_read
from src.formula.tree import FormatError


def revision(db):
    return tuple(
        db.execute("""SELECT last_seq, (SELECT coalesce(max(edit_seq),0) FROM user_edits)
                               FROM dialogue_info""").fetchone()
    )


def known_predicates(db, groups):
    names = {
        r["predicate"]
        for k in ("targets", "external")
        for r in groups[k].values()
        if not r.get("excluded")
    }
    names.update(row[0] for row in db.execute("SELECT DISTINCT predicate FROM atoms"))
    rows = db.execute("""SELECT c.new_predicates FROM llm_calls c
                         JOIN messages m ON m.id=c.message_id
                         WHERE m.status='processed' AND c.final_read IS NOT NULL""")
    for row in rows:
        names.update(json.loads(row[0]))
    return sorted(names)


def prepare_context(db, speaker, text, role):
    if not isinstance(text, str) or not text.strip():
        raise InputError("메시지 원문이 필요합니다")
    with transaction(db):
        version = revision(db)
        n = version[0] + 1
        key = f"m{n}"
        groups = effective_catalog(db)
        who, new = register_speaker(groups, speaker, role, key)
        if (
            groups["people"][who]["role"] != role
            and db.execute(
                """SELECT 1 FROM user_edits WHERE entity_kind='participant' AND entity_id=?
                  AND operation='add'
                  UNION ALL SELECT 1 FROM messages WHERE speaker_id=? LIMIT 1""",
                (who, who),
            ).fetchone()
        ):
            raise InputError("화자 역할이 이미 확인된 참여자와 충돌합니다")
        message = dict(id=key, seq=n, speaker_name=speaker, role=role, text=text, speaker_id=who)
        history = [
            dict(row)
            for row in db.execute(
                "SELECT id,seq,speaker_name,role,text,speaker_id,status FROM messages ORDER BY seq"
            )
        ]
        sentences = [
            dict(row)
            for row in db.execute(
                """SELECT id,spans,status,speaker_id,parent_id,simple_text,read_item
                   FROM sentences ORDER BY rowid"""
            )
        ]
        for row in sentences:
            row["spans"] = json.loads(row["spans"])
            item = json.loads(row.pop("read_item") or "{}")
            row["has_conditions"] = bool(item.get("conditions"))
            row["has_results"] = bool(item.get("results"))
        info = db.execute(
            "SELECT dialogue_id,rule_version,prompt_version FROM dialogue_info"
        ).fetchone()
        context = dict(
            **dict(info),
            message=message,
            history=history,
            sentences=sentences,
            known_predicates=known_predicates(db, groups),
            entities={
                kind: [
                    {k: v for k, v in row.items() if k not in ("evidence", "excluded")}
                    for row in rows.values()
                    if not row.get("excluded")
                ]
                for kind, rows in groups.items()
            },
        )
    return context, groups, new, version


@dataclass
class Attempt:
    request: Request
    model: str
    options: dict
    response_model: str | None = None
    raw: str | None = None
    call_error: str | None = None
    errors: list = field(default_factory=list)
    new_predicates: list = field(default_factory=list)


def failure_reason(error):
    name = type(error).__name__
    return f"{error} ({name})" if str(error) else name


def read_message(reader, context, groups):
    req = Request(context)
    attempts = []
    previous = None
    for number in (1, 2):
        try:
            reply = reader.read(req)
        except CallFailure as error:
            attempts.append(Attempt(req, reader.model, reader.options, call_error=str(error)))
            return attempts, None, ("call", str(error))
        attempt = Attempt(req, reader.model, reader.options, reply.model, reply.raw)
        attempts.append(attempt)
        try:
            checked = validate_read(reply.raw, context, groups)
        except Exception as error:
            return attempts, None, ("validation", failure_reason(error))
        if number == 1:
            previous = checked
        if reply.truncated:
            checked = Checked()
            checked.reject(
                "message",
                FormatError("response.finish_reason", "응답이 길이 제한에서 끊겼습니다"),
                context["message"]["id"],
            )
        if number == 2:
            keep_missing_spans(previous, checked, context["message"]["id"])
        attempt.errors = checked.errors
        attempt.new_predicates = checked.new_predicates
        if not checked.errors or number == 2:
            return attempts, checked, None
        req = Request(context, 2, reply.raw, checked.errors)
    raise AssertionError("읽기 시도 횟수")


def make_propositions(db, sentences, checked):
    """3단계에서 명제식과 원자 연결을 채운다."""


def check_message(db, message, checked):
    count, last = db.execute("SELECT count(*),max(seq) FROM messages").fetchone()
    if count != last or last != message["seq"]:
        raise InputError("메시지 순번이 맞지 않습니다")
    if db.execute("PRAGMA foreign_key_check").fetchone():
        raise InputError("존재하지 않는 행을 참조합니다")
    if db.execute("SELECT 1 FROM sentences WHERE status='new'").fetchone():
        raise InputError("처리하지 않은 문장이 남았습니다")


GENERATION_OPTIONS = frozenset(
    (
        "temperature",
        "top_p",
        "top_k",
        "seed",
        "num_predict",
        "max_tokens",
        "max_completion_tokens",
        "frequency_penalty",
        "presence_penalty",
        "repeat_penalty",
    )
)


def recorded_options(options):
    allowed = {
        k: v for k, v in options.items() if k in GENERATION_OPTIONS and type(v) in (float, int)
    }
    omitted = sorted(options.keys() - allowed.keys())
    if omitted:
        allowed["omitted_keys"] = omitted
    return allowed


def write_calls(db, context, attempts, checked):
    ids = context_ids(context)
    for attempt in attempts:
        req = attempt.request
        final = attempt is attempts[-1] and checked is not None
        db.execute(
            """INSERT INTO llm_calls (
            message_id,attempt,first_seq,last_seq,context_ids,request_hash,prompt_version,
            requested_model,response_model,options,raw_text,retry_errors,errors,new_predicates,
            call_error,final_read,final_held) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                context["message"]["id"],
                req.attempt,
                1,
                context["message"]["seq"],
                encode(ids),
                req.digest(),
                context["prompt_version"],
                attempt.model,
                attempt.response_model,
                encode(recorded_options(attempt.options)),
                attempt.raw,
                encode(req.errors),
                encode(attempt.errors),
                encode(attempt.new_predicates),
                attempt.call_error,
                encode(checked.data()) if final else None,
                int(checked.held) if final else None,
            ),
        )


def append_message(db, speaker, text, *, reader, role="human", hook=None, before_commit=None):
    context, groups, new_speaker, version = prepare_context(db, speaker, text, role)
    message = context["message"]
    attempts, checked, failure = read_message(reader, context, groups)
    if failure is None and groups["people"][message["speaker_id"]]["role"] != role:
        failure = ("speaker", "앞 발언에서 추정한 역할과 현재 화자의 역할이 다릅니다")
    with transaction(db, write=True):
        if revision(db) != version:
            raise InputError("읽는 동안 대화 순번 또는 사용자 고침이 바뀌었습니다")
        db.execute(
            """INSERT INTO messages(id,seq,speaker_name,role,text,status)
                     VALUES (:id,:seq,:speaker_name,:role,:text,'pending')""",
            message,
        )
        if failure is None:
            db.execute("SAVEPOINT effects")
            step = "entities"
            try:
                if new_speaker:
                    insert_entity(db, "people", new_speaker)
                for kind in TABLE:
                    for row in checked.new_entities[kind]:
                        insert_entity(db, kind, row)
                step = "sentences"
                sentences = make_sentences(db, message, checked)
                step = "propositions"
                make_propositions(db, sentences, checked)
                step = "corrections"
                apply_corrections(db, sentences, checked)
                step = "reprocess"
                reprocess_sentences(db, message, sentences, checked)
                step = "check"
                if hook is not None:
                    hook(db, message)
                check_message(db, message, checked)
                db.execute(
                    "UPDATE messages SET speaker_id=?,status='processed' WHERE id=?",
                    (message["speaker_id"], message["id"]),
                )
            except Exception as error:
                db.execute("ROLLBACK TO effects")
                failure = (step, failure_reason(error))
            db.execute("RELEASE effects")
        if failure is not None:
            db.execute(
                "UPDATE messages SET status='failed',failure_code=?,failure_reason=? WHERE id=?",
                (*failure, message["id"]),
            )
        write_calls(db, context, attempts, checked)
        db.execute("UPDATE dialogue_info SET last_seq=?", (message["seq"],))
        if before_commit is not None:
            before_commit(db, message)
    return dict(
        message=message["id"],
        status="failed" if failure else "processed",
        read=checked.data() if checked is not None and failure is None else None,
        failure=dict(code=failure[0], reason=failure[1]) if failure else None,
    )


def append_dialogue(db, messages, *, reader, hook=None):
    return [append_message(db, **message, reader=reader, hook=hook) for message in messages]
