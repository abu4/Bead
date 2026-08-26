from collections.abc import Iterable

from .values import Trit, coerce_trit


def ternary_not(value: Trit | int) -> Trit:
    return Trit(-coerce_trit(value))


def ternary_min(values: Iterable[Trit | int]) -> Trit:
    normalized = [coerce_trit(value) for value in values]
    if not normalized:
        raise ValueError("ternary_min requires at least one input")
    return min(normalized)


def ternary_max(values: Iterable[Trit | int]) -> Trit:
    normalized = [coerce_trit(value) for value in values]
    if not normalized:
        raise ValueError("ternary_max requires at least one input")
    return max(normalized)


def ternary_and(values: Iterable[Trit | int]) -> Trit:
    return ternary_min(values)


def ternary_or(values: Iterable[Trit | int]) -> Trit:
    return ternary_max(values)


def ternary_nand(values: Iterable[Trit | int]) -> Trit:
    return ternary_not(ternary_and(values))


def ternary_nor(values: Iterable[Trit | int]) -> Trit:
    return ternary_not(ternary_or(values))