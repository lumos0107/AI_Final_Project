"""날짜, 같은 주의 요일, 하루 안의 시각, 낱개 수를 비교할 값으로 바꾼다."""

import re
from datetime import date

WEEK = tuple(day + "요일" for day in "월화수목금토일")
UNITS = {"date": "일", "weekday": "요일", "time": "시각"}
LIMITS = ("amount_limit", "measure_limit")
VALUES = ("amount_value", "measure_value")


def magnitude(fact):
    if fact["kind"] == "amount_limit":
        return fact["threshold_won"]
    if fact["kind"] == "amount_value":
        return fact["value_won"]
    dimension, unit, value = fact["dimension"], fact["unit"], fact["value"]
    if dimension in UNITS and unit != UNITS[dimension]:
        raise ValueError("비교 종류에 맞지 않는 단위입니다")
    if dimension == "date" and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return date.fromisoformat(value).toordinal()
    if dimension == "weekday" and value in WEEK:
        return WEEK.index(value)
    if dimension == "time" and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        return int(value[:2]) * 60 + int(value[3:])
    if dimension == "quantity" and re.fullmatch(r"0|[1-9][0-9]*", value):
        return int(value)
    raise ValueError("비교할 값을 읽을 수 없습니다")


def description(fact):
    value = fact["value"]
    if fact["dimension"] == "quantity":
        value += fact["unit"]
    text = f"{fact['metric']} {value}"
    if fact["kind"] == "measure_value":
        return text
    words = (
        ("이상", "이하", "초과", "미만")
        if fact["dimension"] == "quantity"
        else ("이후", "이전", "후", "전")
    )
    return text + " " + dict(zip(("ge", "le", "gt", "lt"), words, strict=True))[fact["cmp"]]
