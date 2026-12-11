"""모델 응답과 저장본의 JSON을 같은 규칙으로 읽는다."""

import json

from src.formula.tree import FormatError


def read_json(text, path):
    def object_from_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise FormatError(path, f"중복 JSON 키 {key!r}입니다")
            result[key] = value
        return result

    def reject_constant(value):
        raise FormatError(path, f"비표준 JSON 숫자 {value}입니다")

    try:
        return json.loads(text, object_pairs_hook=object_from_pairs, parse_constant=reject_constant)
    except FormatError:
        raise
    except json.JSONDecodeError as error:
        raise FormatError(path, f"JSON {error.lineno}행 {error.colno}열: {error.msg}") from error
    except (ValueError, RecursionError) as error:
        raise FormatError(path, f"JSON을 읽을 수 없습니다: {error}") from error
