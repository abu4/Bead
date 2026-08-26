from enum import IntEnum


class Trit(IntEnum):
    """One balanced-ternary digit."""

    NEGATIVE = -1
    ZERO = 0
    POSITIVE = 1

    @classmethod
    def from_int(cls, value: int) -> "Trit":
        if isinstance(value, bool) or value not in (-1, 0, 1):
            raise ValueError("a Trit must be -1, 0 or 1")
        return cls(value)


def coerce_trit(value: Trit | int) -> Trit:
    if isinstance(value, Trit):
        return value
    return Trit.from_int(value)