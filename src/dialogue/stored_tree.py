"""저장 나무의 모양을 검사하고 실제 원자와 아직 펼치지 않은 인원 규칙을 꺼낸다."""

import re

from src.formula.tree import FormatError, count_bounds, operation_args, parse_tree, require_fields


class CountRuleError(FormatError):
    """저장용 인원 마디가 04 문서 13장 17번을 어겼다."""


def inspect_formula(value, path="formula"):
    atoms, rules = set(), []

    def visit(node, path):
        if not isinstance(node, dict):
            raise FormatError(path, "명제식 객체가 필요합니다")
        op = node.get("op")
        if op == "atom":
            atoms.add(parse_tree(node, path).id)
        elif op == "count":
            try:
                require_fields(node, ("op", "rule", "cmp", "k"), path)
                if node["k"] not in ("all", "some") or node["cmp"] != "ge":
                    count_bounds(node, path)
                rule = require_fields(
                    node["rule"], ("from", "predicate", "event", "exclude_subject"), path + ".rule"
                )
                if rule["from"] != "targets" or not (
                    isinstance(rule["predicate"], str) and rule["predicate"].strip()
                ):
                    raise FormatError(path + ".rule", "판정 대상과 서술이 필요합니다")
                for field, prefix in (("event", "e"), ("exclude_subject", "p")):
                    key = rule[field]
                    if key is not None and not (
                        isinstance(key, str) and re.fullmatch(prefix + r"[1-9][0-9]*", key)
                    ):
                        raise FormatError(path + ".rule." + field, "참조 종류가 다릅니다")
            except FormatError as error:
                raise CountRuleError(error.path, "셀 사람의 규칙 또는 경계 오류") from error
            rules.append(rule)
        else:
            for i, arg in enumerate(operation_args(node, path)):
                visit(arg, f"{path}.args[{i}]")

    visit(value, path)
    return atoms, rules
