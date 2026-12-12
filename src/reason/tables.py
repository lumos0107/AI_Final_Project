"""원자의 모든 참·거짓 배정을 한 정수의 비트로 두고 명제식을 한 번에 계산한다.

비트 a는 배정 a이고, 배정 a에서 i번째 원자는 (a >> i) & 1이다. 식의 표는 그 식이 참인 배정의
비트만 켠 정수라서, "그리고"는 &, "따라 나온다"는 (전제 & ~결론) == 0으로 확인한다.
"""

from src.formula.tree import Atom, Count, atom_ids

LIMIT = 20


class TooManyAtoms(ValueError):
    """한 번에 따질 원자가 너무 많다."""


class Space:
    def __init__(self, atoms):
        self.atoms = tuple(atoms)
        size = len(self.atoms)
        if size > LIMIT:
            raise TooManyAtoms(
                f"명제에 나온 원자가 {size}개라 {LIMIT}개까지인 계산 범위를 넘습니다"
            )
        self.full = (1 << (1 << size)) - 1
        self.column = {}
        for i, key in enumerate(self.atoms):
            block = ((1 << (1 << i)) - 1) << (1 << i)
            self.column[key] = block * (self.full // ((1 << (1 << (i + 1))) - 1))

    def table(self, tree):
        if isinstance(tree, Atom):
            return self.column[tree.id]
        args = [self.table(arg) for arg in tree.args]
        if isinstance(tree, Count):
            exact = [self.full]  # exact[j]: 지금까지 본 원자 가운데 정확히 j개가 참
            for arg in args:
                grown = [exact[0] & ~arg]
                grown += [(exact[j] & ~arg) | (exact[j - 1] & arg) for j in range(1, len(exact))]
                exact = grown + [exact[-1] & arg]
            chosen = exact[tree.k :] if tree.cmp == "ge" else exact[: tree.k + 1]
            total = 0
            for part in chosen:
                total |= part
            return total & self.full
        if tree.op == "not":
            return self.full & ~args[0]
        if tree.op == "imp":
            return (self.full & ~args[0]) | args[1]
        if tree.op == "iff":
            return self.full & ~(args[0] ^ args[1])
        total = args[0]
        for arg in args[1:]:
            total = total & arg if tree.op == "and" else total | arg
        return total

    def conjunction(self, tables):
        total = self.full
        for table in tables:
            total &= table
        return total

    def witness(self, table):
        """표가 참인 배정 하나. 없으면 None."""
        if not table:
            return None
        index = (table & -table).bit_length() - 1
        return {key: bool(index >> i & 1) for i, key in enumerate(self.atoms)}


def atoms_of(trees):
    seen = []
    for tree in trees:
        for key in atom_ids(tree):
            if key not in seen:
                seen.append(key)
    return seen
