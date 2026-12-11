"""원자 표시 이름으로 논리식을 읽을 수 있게 쓴다."""


def formula_text(node, labels):
    op = node["op"]
    if op == "atom":
        return labels[node["id"]]
    args = [formula_text(child, labels) for child in node["args"]]
    if op == "not":
        return f"아님({args[0]})"
    if op == "count":
        bound = "이상" if node["cmp"] == "ge" else "이하"
        return f"참인 수({', '.join(args) or '대상 없음'})가 {node['k']}명 {bound}"
    symbol = {"and": " ∧ ", "or": " ∨ ", "imp": " → ", "iff": " ↔ "}[op]
    return f"({symbol.join(args)})"
