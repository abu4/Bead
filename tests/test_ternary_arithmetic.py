import pytest

from zturn.ternary import Trit, ternary_add, ternary_mux


@pytest.mark.parametrize("left,right,sum_value,carry", [
    (-1, -1, Trit.POSITIVE, Trit.NEGATIVE),
    (-1, 0, Trit.NEGATIVE, Trit.ZERO),
    (0, 0, Trit.ZERO, Trit.ZERO),
    (0, 1, Trit.POSITIVE, Trit.ZERO),
    (1, 1, Trit.NEGATIVE, Trit.POSITIVE),
])
def test_balanced_ternary_add(left, right, sum_value, carry):
    assert ternary_add(left, right) == type(ternary_add(left, right))(sum_value, carry)


def test_ternary_mux_selects_each_value():
    assert [ternary_mux(-1, 0, 1, select) for select in Trit] == list(Trit)