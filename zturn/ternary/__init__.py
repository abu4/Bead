"""Pure ternary value and logic primitives for Zturn."""

from .logic import ternary_and, ternary_nand, ternary_nor, ternary_not, ternary_or
from .truth_table import truth_table
from .values import Trit, coerce_trit

__all__ = [
    "Trit",
    "coerce_trit",
    "ternary_and",
    "ternary_nand",
    "ternary_nor",
    "ternary_not",
    "ternary_or",
    "truth_table",
]