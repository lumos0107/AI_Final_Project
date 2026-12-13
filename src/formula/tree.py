"""계산 입력에 쓰는 논리식 나무와 한 가지 원자 배정에 대한 계산."""

import json
import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Atom:
    id: str


@dataclass(frozen=True)
class Operation:
    op: Literal["not", "and", "or", "imp", "iff"]
    args: tuple[Tree, ...]


@dataclass(frozen=True)
class Count:
    args: tuple[Atom, ...]
    cmp: Literal["ge", "le"]
    k: int


type Tree = Atom | Operation | Count


class FormatError(ValueError):
    """JSON 안에서 문제가 생긴 칸의 경로를 포함하는 오류."""

    def __init__(self, path: str, reason: str):
        self.path = path
        super().__init__(f"{path}: {reason}")


def require_fields(value: object, names: tuple[str, ...], path: str) -> dict:
    if not isinstance(value, dict):
        raise FormatError(path, "객체가 필요합니다")
    for name in names:
        if name not in value:
            raise FormatError(f"{path}.{name}", "필수 칸이 없습니다")
    for name in value:
        if name not in names:
            raise FormatError(f"{path}.{name}", "정의하지 않은 칸입니다")
    return value


def english_id(value: object, path: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", value):
        raise FormatError(path, "영문 소문자로 시작하는 영어 ID가 필요합니다")
    return value


def count_bounds(value, path):
    if value["cmp"] not in ("ge", "le"):
        raise FormatError(f"{path}.cmp", "ge 또는 le가 필요합니다")
    if type(value["k"]) is not int or value["k"] < 0:
        raise FormatError(f"{path}.k", "0 이상의 정수가 필요합니다")


def operation_args(value, path):
    op = value.get("op")
    if op not in ("not", "and", "or", "imp", "iff"):
        raise FormatError(f"{path}.op", f"모르는 op {op!r}")
    require_fields(value, ("op", "args"), path)
    args_path = f"{path}.args"
    args = value["args"]
    if not isinstance(args, list):
        raise FormatError(args_path, "배열이 필요합니다")
    if op == "not" and len(args) != 1:
        raise FormatError(args_path, "not의 인자는 1개입니다")
    if op in ("imp", "iff") and len(args) != 2:
        raise FormatError(args_path, f"{op}의 인자는 2개입니다")
    if op in ("and", "or") and len(args) < 2:
        raise FormatError(args_path, f"{op}의 인자는 2개 이상입니다")
    return args


def parse_tree(value: object, path: str = "formula") -> Tree:
    """json.loads 결과를 검사해 나무로 읽는다."""
    if not isinstance(value, dict):
        raise FormatError(path, "논리식 객체가 필요합니다")
    op = value.get("op")
    if op == "atom":
        require_fields(value, ("op", "id"), path)
        return Atom(english_id(value["id"], f"{path}.id"))
    args_path = f"{path}.args"
    if op == "count":
        require_fields(value, ("op", "args", "cmp", "k"), path)
        count_bounds(value, path)
        args = value["args"]
        if not isinstance(args, list):
            raise FormatError(args_path, "배열이 필요합니다")
        members = []
        seen = set()
        for i, item in enumerate(args):
            member_path = f"{args_path}[{i}]"
            member = parse_tree(item, member_path)
            if not isinstance(member, Atom):
                raise FormatError(member_path, "인원은 원자만 셉니다")
            if member.id in seen:
                raise FormatError(f"{member_path}.id", "중복된 인원 원자입니다")
            seen.add(member.id)
            members.append(member)
        return Count(tuple(members), value["cmp"], value["k"])

    args = operation_args(value, path)
    return Operation(op, tuple(parse_tree(arg, f"{args_path}[{i}]") for i, arg in enumerate(args)))


def tree_to_data(tree: Tree) -> dict:
    """json.dumps에 넘길 수 있도록 칸과 인자 순서를 보존한다."""
    if isinstance(tree, Atom):
        return {"op": "atom", "id": tree.id}
    args = [tree_to_data(arg) for arg in tree.args]
    if isinstance(tree, Count):
        return {"op": "count", "args": args, "cmp": tree.cmp, "k": tree.k}
    return {"op": tree.op, "args": args}


def tree_from_json(text: str) -> Tree:
    try:
        value = json.loads(text)
    except json.JSONDecodeError as error:
        raise FormatError(
            "formula", f"JSON {error.lineno}행 {error.colno}열: {error.msg}"
        ) from error
    return parse_tree(value)


def tree_to_json(tree: Tree) -> str:
    return json.dumps(tree_to_data(tree), ensure_ascii=False, separators=(",", ":"))


def atom_references(tree: Tree, path: str) -> Iterator[tuple[str, str]]:
    """원자마다 ID와 원본 JSON 경로를 함께 돌려준다."""
    if isinstance(tree, Atom):
        yield tree.id, f"{path}.id"
    else:
        for i, arg in enumerate(tree.args):
            yield from atom_references(arg, f"{path}.args[{i}]")


def atom_ids(tree: Tree) -> list[str]:
    return sorted({name for name, _ in atom_references(tree, "formula")})


def evaluate(tree: Tree, values: Mapping[str, bool]) -> bool:
    if isinstance(tree, Atom):
        value = values[tree.id]
        if type(value) is not bool:
            raise ValueError(f"{tree.id}: 참·거짓 값이 필요합니다")
        return value

    args = [evaluate(arg, values) for arg in tree.args]
    if isinstance(tree, Count):
        total = sum(args)
        return total >= tree.k if tree.cmp == "ge" else total <= tree.k
    match tree.op:
        case "not":
            return not args[0]
        case "and":
            return all(args)
        case "or":
            return any(args)
        case "imp":
            return not args[0] or args[1]
        case "iff":
            return args[0] == args[1]
    raise ValueError(f"모르는 op {tree.op!r}")
