from dataclasses import dataclass

from .values import Trit, coerce_trit


@dataclass(frozen=True)
class AddResult:
    sum: Trit
    carry: Trit


def ternary_add(left: Trit | int, right: Trit | int) -> AddResult:
    total = int(coerce_trit(left)) + int(coerce_trit(right))
    if total > 1:
        return AddResult(Trit.NEGATIVE, Trit.POSITIVE)
    if total < -1:
        return AddResult(Trit.POSITIVE, Trit.NEGATIVE)
    return AddResult(Trit(total), Trit.ZERO)


def ternary_mux(negative: Trit | int, zero: Trit | int, positive: Trit | int, select: Trit | int) -> Trit:
    choices = {Trit.NEGATIVE: negative, Trit.ZERO: zero, Trit.POSITIVE: positive}
    return coerce_trit(choices[coerce_trit(select)])