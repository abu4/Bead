"""Pure ternary value, logic, and arithmetic primitives for Zturn."""

from .arithmetic import AddResult, ternary_add, ternary_mux
from .logic import ternary_and, ternary_nand, ternary_nor, ternary_not, ternary_or
from .truth_table import truth_table
from .values import Trit, coerce_trit

__all__ = [
    "Trit",
    "AddResult",
    "coerce_trit",
    "ternary_and",
    "ternary_nand",
    "ternary_nor",
    "ternary_not",
    "ternary_or",
    "truth_table",
    "ternary_add",
    "ternary_mux",
]