import pytest

from zturn.ternary import (
    Trit,
    ternary_and,
    ternary_nand,
    ternary_nor,
    ternary_not,
    ternary_or,
    truth_table,
)


def test_trit_accepts_only_balanced_values():
    assert [Trit.from_int(value) for value in (-1, 0, 1)] == list(Trit)
    with pytest.raises(ValueError):
        Trit.from_int(2)
    with pytest.raises(ValueError):
        Trit.from_int(True)


def test_ternary_not_has_complete_three_value_behavior():
    assert [ternary_not(value) for value in Trit] == [Trit.POSITIVE, Trit.ZERO, Trit.NEGATIVE]


def test_ternary_lattice_logic():
    assert ternary_and([Trit.POSITIVE, Trit.ZERO, Trit.NEGATIVE]) == Trit.NEGATIVE
    assert ternary_or([Trit.NEGATIVE, Trit.ZERO, Trit.POSITIVE]) == Trit.POSITIVE
    assert ternary_nand([Trit.POSITIVE, Trit.ZERO]) == Trit.ZERO
    assert ternary_nor([Trit.NEGATIVE, Trit.ZERO]) == Trit.ZERO


def test_truth_table_generates_all_input_combinations():
    rows = truth_table(["a", "b"], lambda a, b: ternary_and([a, b]))
    assert len(rows) == 9
    assert rows[0] == {"a": Trit.NEGATIVE, "b": Trit.NEGATIVE, "output": Trit.NEGATIVE}
    assert rows[-1] == {"a": Trit.POSITIVE, "b": Trit.POSITIVE, "output": Trit.POSITIVE}