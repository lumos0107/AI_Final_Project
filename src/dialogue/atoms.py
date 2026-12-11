"""주체·서술·사건에서 대화 안의 원자 이름과 한글 문장을 만든다."""

from src.dialogue.sentences import phrase

PREDICATE_NAMES = {"참석": "attend", "신청": "apply", "발송": "ship"}


def atom_id(subject, predicate, event):
    token = PREDICATE_NAMES.get(predicate)
    if token is None:
        token = "u" + predicate.encode("utf-8").hex()
    return f"dlg_{subject or 'none'}_{token}_{event or 'none'}"


def ensure_atom(db, subject, predicate, event, names, *, label=None):
    key = atom_id(subject, predicate, event)
    if label is None:
        fact = dict(kind="fact", subject=subject, predicate=predicate, event=event, negation=None)
        label = phrase(fact, names, "") + "."
    db.execute(
        """INSERT INTO atoms(id,label,subject_id,predicate,event_id) VALUES (?,?,?,?,?)
           ON CONFLICT(id) DO NOTHING""",
        (key, label, subject, predicate, event),
    )
    return key
