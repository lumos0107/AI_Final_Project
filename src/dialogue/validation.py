"""읽기 스키마와 현재 대화의 참조를 검사하고 발언 단위 결과를 돌려준다."""

import json
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass, field

from src.dialogue.entities import TABLE, add_declaration, is_local_ref
from src.dialogue.measures import magnitude
from src.dialogue.readers import SCHEMA
from src.formula.tree import FormatError, require_fields


def shape(value, schema, path):
    if "$ref" in schema:
        return shape(value, SCHEMA["$defs"][schema["$ref"].split("/")[-1]], path)
    if "anyOf" in schema:
        for branch in schema["anyOf"]:
            node = SCHEMA["$defs"][branch["$ref"].split("/")[-1]] if "$ref" in branch else branch
            if node.get("type") == "object":
                if (
                    isinstance(value, dict)
                    and value.get("kind") in node["properties"]["kind"]["enum"]
                ):
                    return shape(value, node, path)
            elif node["type"] == (
                "null" if value is None else "integer" if type(value) is int else "string"
            ):
                return shape(value, node, path)
        raise FormatError(path, "허용한 값의 종류가 아닙니다")
    kind = schema["type"]
    if kind == "object":
        require_fields(value, schema["required"], path)
        for key, child in schema["properties"].items():
            shape(value[key], child, f"{path}.{key}")
    elif kind == "array":
        if not isinstance(value, list):
            raise FormatError(path, "배열이 필요합니다")
        for i, child in enumerate(value):
            shape(child, schema["items"], f"{path}[{i}]")
    elif kind == "string":
        if isinstance(value, str):
            try:
                value.encode("utf-8")
            except UnicodeEncodeError:
                raise FormatError(path, "저장할 수 없는 문자열입니다") from None
        if (
            not isinstance(value, str)
            or not value.strip()
            or value not in schema.get("enum", [value])
        ):
            raise FormatError(path, "비어 있지 않은 허용 문자열이 필요합니다")
    elif kind == "integer":
        if type(value) is not int or value < 0:
            raise FormatError(path, "0 이상의 정수가 필요합니다")
    elif kind == "boolean" and type(value) is not bool:
        raise FormatError(path, "참·거짓 값이 필요합니다")
    elif kind == "null" and value is not None:
        raise FormatError(path, "null이 필요합니다")


# 다시 시도할 때 읽는 쪽이 고칠 곳을 알 수 있게, 맞는 모양을 같이 적는다.
NO_PROPOSITION_FIX = (
    "명제 없는 말은 reason을 question, greeting, cancellation, other 가운데 하나로 두고"
    " results와 conditions를 비웁니다"
)
DIRECT_SOURCE_FIX = "직접 발언의 source는 speaker와 같은 참여자 ID입니다"
JOIN_FIX = "목록이 있으면 묶음을 all 또는 any로, 목록이 비었으면 null로 둡니다"
# 명제 없는 말의 사유를 한국어로 적어도 같은 값으로 받는다.
NO_PROPOSITION_REASONS = {
    "질문": "question",
    "인사": "greeting",
    "취소": "cancellation",
    "기타": "other",
}
MERGE_FILLS_FIX = "묶는 앞말에서 빌린 것은 빼고 다른 앞말에서 빌린 것만 fills에 적으세요."
MERGE_CONDITION_FIX = (
    "items에 현재 말만 인용한 조건 조각을 넣으세요. kind=held, results=[], result_join=null로 "
    "두고 reason에 보류 사유를 적으세요. "
    "conditions, condition_kind, condition_join을 채우세요. " + MERGE_FILLS_FIX
)
MERGE_RESULT_FIX = (
    "items에 현재 말만 인용한 결과 조각을 넣으세요. kind=claim, reason=null로 두고 "
    "results에 결과를, result_join에 all 또는 any를 적으세요. "
    "조건 목록은 [], 종류와 묶음은 null입니다. " + MERGE_FILLS_FIX
)


@dataclass
class Checked:
    new_entities: dict = field(default_factory=lambda: {k: [] for k in TABLE})
    items: list = field(default_factory=list)
    revisions: list = field(default_factory=list)
    item_indices: list = field(default_factory=list)
    revision_indices: list = field(default_factory=list)
    holds: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    new_predicates: list = field(default_factory=list)
    processing_notes: list = field(default_factory=list)

    def reject(self, owner, error, message):
        issue = dict(path=error.path, reason=str(error).removeprefix(error.path + ": "))
        self.errors.append(issue)
        self.holds.append(dict(owner=owner, message=message, **issue))

    def data(self):
        return dict(
            new_entities=self.new_entities,
            items=self.items,
            revisions=self.revisions,
            holds=self.holds,
            new_predicates=self.new_predicates,
            processing_notes=self.processing_notes,
        )

    @property
    def held(self):
        return bool(
            self.holds
            or any(it["kind"] == "held" for it in self.items)
            or any(r["replacement"]["kind"] == "held" for r in self.revisions)
        )


class Inspector:
    def __init__(self, context, groups):
        self.current = context["message"]
        self.messages = {m["id"]: m for m in [*context["history"], self.current]}
        self.sentences = {s["id"]: s for s in context["sentences"]}
        self.groups = deepcopy(groups)
        self.known = {
            k for rows in groups.values() for k, r in rows.items() if not r.get("excluded")
        }
        self.local = {}
        self.known_predicates = set(context["known_predicates"])
        self.result = Checked()

    def hold_entry(self, path, error, row):
        self.result.reject(path, error, self.current["id"])
        cited = row.get("evidence") if isinstance(row, dict) else None
        spans = []
        for citation in cited if isinstance(cited, list) else []:
            if not isinstance(citation, dict):
                continue
            quote = {k: citation.get(k) for k in ("message", "quote")}
            try:
                shape(quote, SCHEMA["$defs"]["quote"], path + ".evidence")
                self.locate(quote, path + ".evidence")
            except FormatError:
                continue
            spans.append(quote)
        self.result.holds[-1]["evidence"] = spans

    def resolve(self, key, kinds, path):
        if key is None:
            return None
        resolved = self.local.get(key, key)
        if key not in self.local and key not in self.known:
            raise FormatError(path, "목록에 없는 ID입니다")
        if not any(resolved in self.groups[kind] for kind in kinds):
            raise FormatError(path, "참조 ID 종류가 다릅니다")
        return resolved

    def locate(self, citation, path):
        msg = self.messages.get(citation["message"])
        if msg is None:
            raise FormatError(path + ".message", "없는 메시지 또는 미래 메시지입니다")
        text, quote = msg["text"], citation["quote"]
        start = text.find(quote)
        if start < 0 or text.find(quote, start + 1) >= 0:
            raise FormatError(path + ".quote", "원문에서 인용 위치 하나를 찾을 수 없습니다")
        citation.update(start=start, end=start + len(quote))
        return msg

    def evidence(self, row, path):
        quotes = row["evidence"]
        for i, citation in enumerate(quotes):
            self.locate(citation, f"{path}.evidence[{i}]")
        seqs = [self.messages[q["message"]]["seq"] for q in quotes]
        if not seqs or seqs[-1] != self.current["seq"] or seqs != sorted(seqs):
            raise FormatError(path + ".evidence", "근거는 순서대로 현재 메시지까지 필요합니다")

    def anchor(self, anchor, path):
        msg = self.locate(anchor, path)
        if msg["seq"] >= self.current["seq"]:
            raise FormatError(path + ".message", "앞 메시지만 참조할 수 있습니다")
        key = anchor["sentence_id"]
        candidates = {
            s["id"]
            for s in self.sentences.values()
            if s["status"] != "replaced"
            and any(
                span["message"] == msg["id"]
                and span["start"] <= anchor["start"]
                and anchor["end"] <= span["end"]
                for span in s["spans"]
            )
        }
        if key is not None:
            if key not in candidates:
                raise FormatError(path + ".sentence_id", "인용을 포함하는 앞 문장이 필요합니다")
        else:
            leaves = candidates.copy()
            for candidate in candidates:
                parent = self.sentences[candidate]["parent_id"]
                while parent is not None:
                    leaves.discard(parent)
                    parent = self.sentences[parent]["parent_id"]
            if len(leaves) != 1:
                raise FormatError(path + ".sentence_id", "인용으로 앞 문장 하나를 정할 수 없습니다")
            anchor["sentence_id"] = leaves.pop()
        return msg

    def predicates(self, names):
        for name in names:
            if name not in self.known_predicates and name not in self.result.new_predicates:
                self.result.new_predicates.append(name)

    def declaration(self, group, row, path, duplicates):
        spec = SCHEMA["$defs"]["discoveries"]["properties"][group]["items"]
        shape(row, spec, path)
        ref = row.pop("ref")
        if duplicates[ref] != 1 or not is_local_ref(ref, group):
            raise FormatError(path + ".ref", "종류에 맞는 고유한 지역 참조가 필요합니다")
        self.evidence(row, path)
        if "event" in row:
            row["event"] = self.resolve(row["event"], ("events",), path + ".event")
        if "subject" in row:
            row["subject"] = self.resolve(row["subject"], ("people", "external"), path + ".subject")
        key, new = add_declaration(group, row, self.groups, path)
        self.local[ref] = key
        if new is not None:
            self.result.new_entities[group].append(new)
        if "predicate" in row:
            self.predicates([row["predicate"]])

    def item(self, it, path, speaker):
        self.evidence(it, path)
        it["speaker"] = self.resolve(it["speaker"], ("people",), path + ".speaker")
        if it["speaker"] != speaker:
            raise FormatError(path + ".speaker", "원문의 화자와 다릅니다")
        if not it["hearsay"] and it["source"] == "speaker":
            it["source"] = speaker
        source = it["source"]
        if it["hearsay"]:
            if source is None:
                raise FormatError(path + ".source", "전언 출처 또는 unknown이 필요합니다")
            if source != "unknown":
                it["source"] = self.resolve(source, ("people", "external"), path + ".source")
        elif source != speaker:
            raise FormatError(path + ".source", DIRECT_SOURCE_FIX)
        for i, fill in enumerate(it["fills"]):
            self.anchor(fill["from"], f"{path}.fills[{i}].from")
        if it["relation"]:
            self.anchor(it["relation"]["prior"], path + ".relation.prior")
        if it["kind"] == "no_proposition" and it["reason"] in NO_PROPOSITION_REASONS:
            it["reason"] = NO_PROPOSITION_REASONS[it["reason"]]
        kind, reason = it["kind"], it["reason"]
        if (kind == "claim" and (reason is not None or not it["results"])) or (
            kind == "held" and not reason
        ):
            raise FormatError(path + ".reason", "발언 종류와 결과·보류 사유가 맞지 않습니다")
        if kind == "no_proposition":
            if (
                reason not in ("question", "greeting", "cancellation", "other")
                or it["conditions"]
                or it["results"]
            ):
                raise FormatError(path + ".reason", NO_PROPOSITION_FIX)
            if reason == "cancellation" and (it["relation"] or {}).get("kind") != "correct":
                raise FormatError(path + ".relation", "취소한 앞 문장이 필요합니다")
        if bool(it["conditions"]) != bool(it["condition_kind"]):
            raise FormatError(path + ".condition_kind", "조건 목록과 조건 종류가 맞지 않습니다")
        predicates = []
        for group, join in (("conditions", "condition_join"), ("results", "result_join")):
            # 하나뿐이면 all과 any의 뜻이 같으므로 비운 묶음을 all로 받는다.
            if len(it[group]) == 1 and it[join] is None:
                it[join] = "all"
            if bool(it[group]) != bool(it[join]):
                raise FormatError(path + "." + join, JOIN_FIX)
            for i, fact in enumerate(it[group]):
                field_path = f"{path}.{group}[{i}]"
                if fact["kind"] == "quantified":
                    predicates.append(fact["predicate"])
                if "subject" in fact:
                    fact["subject"] = self.resolve(
                        fact["subject"], ("people", "external"), field_path + ".subject"
                    )
                    predicates.append(fact["predicate"])
                if "event" in fact:
                    fact["event"] = self.resolve(fact["event"], ("events",), field_path + ".event")
                if fact["kind"] in ("measure_limit", "measure_value"):
                    try:
                        magnitude(fact)
                    except ValueError:
                        raise FormatError(
                            field_path, "날짜, 요일, 시각 또는 수량의 값과 단위를 확인하세요"
                        ) from None
                if fact["kind"] == "count" and isinstance(fact["k"], str) and fact["cmp"] != "ge":
                    raise FormatError(field_path, "all과 some은 ge로 셉니다")
                if fact.get("basis") == "unknown":
                    it.update(kind="held", reason="금액이 1인당인지 총액인지 알 수 없습니다")
        self.predicates(predicates)

    def check_merge_part(self, prior, replacement, path):
        mid = self.current["id"]
        here = [q for q in replacement["evidence"] if q["message"] == mid]

        def overlaps(spans):
            return any(q["start"] < s["end"] and s["start"] < q["end"] for q in here for s in spans)

        current = [it for it in self.result.items if overlaps(it["evidence"])]
        if not current:
            # 같은 조각이 다른 검사에서 빠졌거나 인용 위치를 모르면 그 오류만 안내한다.
            for hold in self.result.holds:
                if hold["owner"].startswith("items["):
                    spans = [s for s in hold["evidence"] if s["message"] == mid]
                    if not spans or overlaps(spans):
                        return
            raise FormatError(
                path, MERGE_CONDITION_FIX if prior["has_results"] else MERGE_RESULT_FIX
            )
        if not any(
            bool(it["conditions"]) == prior["has_results"]
            and bool(it["results"]) == prior["has_conditions"]
            for it in current
        ):
            raise FormatError(path + ".replacement", "조건 조각과 결과 발언이 필요합니다")

    def inspect(self, root):
        require_fields(root, ("new_entities", "items", "revisions"), "output")
        declarations = require_fields(root["new_entities"], tuple(TABLE), "new_entities")
        for name, rows in {
            **declarations,
            "items": root["items"],
            "revisions": root["revisions"],
        }.items():
            if not isinstance(rows, list):
                raise FormatError(name, "목록이 필요합니다")
        if not root["items"] and not root["revisions"]:
            raise FormatError("items", "발언 또는 변경 제안이 필요합니다")
        duplicates = Counter(
            row["ref"]
            for rows in declarations.values()
            for row in rows
            if isinstance(row, dict) and isinstance(row.get("ref"), str)
        )
        for group in TABLE:
            for i, row in enumerate(declarations[group]):
                path = f"new_entities.{group}[{i}]"
                try:
                    self.declaration(group, row, path, duplicates)
                except FormatError as error:
                    self.hold_entry(path, error, row)
        for group, definition in (("items", "item"), ("revisions", "revision")):
            for i, row in enumerate(root[group]):
                path = f"{group}[{i}]"
                try:
                    shape(row, SCHEMA["$defs"][definition], path)
                    if group == "items":
                        if any(q["message"] != self.current["id"] for q in row["evidence"]):
                            raise FormatError(
                                path + ".evidence",
                                "앞 발언의 인용은 채움이나 변경 제안으로 연결합니다",
                            )
                        self.item(row, path, self.current["speaker_id"])
                        self.result.items.append(row)
                        self.result.item_indices.append(i)
                    else:
                        old = self.anchor(row["prior"], path + ".prior")
                        prior = self.sentences[row["prior"]["sentence_id"]]
                        if row["kind"] == "release_hold" and prior["status"] != "held":
                            raise FormatError(path + ".prior", "보류 중인 앞 문장이 필요합니다")
                        if row["kind"] == "merge" and (
                            prior["status"] not in ("simple", "held", "proposition")
                            or prior.get("has_conditions", False) == prior.get("has_results", False)
                            or old["seq"] + 1 != self.current["seq"]
                            or old["speaker_id"] != self.current["speaker_id"]
                            or not row["replacement"]["conditions"]
                            or not row["replacement"]["results"]
                            or any(
                                q["message"] not in (old["id"], self.current["id"])
                                for q in row["replacement"]["evidence"]
                            )
                        ):
                            raise FormatError(
                                path + ".prior",
                                "묶음에는 같은 화자의 이웃한 두 메시지와 조건·결과가 필요합니다",
                            )
                        if old["id"] not in [q["message"] for q in row["replacement"]["evidence"]]:
                            raise FormatError(
                                path + ".replacement.evidence", "바뀌는 앞 발언의 근거가 필요합니다"
                            )
                        self.item(row["replacement"], path + ".replacement", old["speaker_id"])
                        if row["kind"] == "merge":
                            self.check_merge_part(prior, row["replacement"], path)
                        self.result.revisions.append(row)
                        self.result.revision_indices.append(i)
                except FormatError as error:
                    source = (
                        row.get("replacement")
                        if group == "revisions" and isinstance(row, dict)
                        else row
                    )
                    self.hold_entry(path, error, source)


def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise FormatError("output", "JSON 객체에 같은 키가 두 번 있습니다")
        try:
            key.encode("utf-8")
        except UnicodeEncodeError:
            raise FormatError("output", "저장할 수 없는 JSON 키입니다") from None
        fields[key] = value
    return fields


def utterance_spans(checked, mid):
    rows = [(item, False) for item in checked.items]
    rows += [(r["replacement"], r["kind"] == "merge") for r in checked.revisions]
    rows += [
        (h, False)
        for h in checked.holds
        if h["owner"].startswith(("items[", "revisions[", "retry["))
    ]
    return {
        (s["start"], s["end"]): (
            s,
            tuple(
                row.get(k) for k in ("kind", "reason", "speaker", "source", "conditions", "results")
            ),
            merge,
        )
        for row, merge in rows
        for s in row.get("evidence", ())
        if s["message"] == mid
    }


def keep_missing_spans(before, after, mid):
    previous = utterance_spans(before, mid)
    current = utterance_spans(after, mid)
    owners = {}
    for interval, (_, meaning, merge) in current.items():
        left, right = interval
        included = [old for old in previous if left <= old[0] and old[1] <= right]
        if len(included) > 1 and not merge:
            matches = [old for old in included if meaning[0] and previous[old][1] == meaning]
            owners[interval] = (
                interval if interval in previous else (matches[0] if len(matches) == 1 else None)
            )
    for (start, end), (span, _, _) in sorted(previous.items()):
        covered = start
        for left, right in sorted(current):
            if (left, right) in owners and owners[left, right] != (start, end):
                continue
            if left > covered:
                break
            covered = max(covered, right)
        if covered < end:
            owner = f"retry[{start}:{end}]"
            after.reject(
                owner, FormatError(owner, "둘째 응답에서 앞 발언의 인용이 빠졌습니다"), mid
            )
            after.holds[-1]["evidence"] = [span]


def validate_read(raw, context, groups):
    inspector = Inspector(context, groups)
    try:
        try:
            root = json.loads(raw, object_pairs_hook=unique_fields)
        except (json.JSONDecodeError, RecursionError) as error:
            raise FormatError(
                "output", f"JSON을 읽을 수 없습니다 ({type(error).__name__})"
            ) from error
        inspector.inspect(root)
    except FormatError as issue:
        inspector.result = Checked()
        inspector.result.reject("message", issue, context["message"]["id"])
    return inspector.result
