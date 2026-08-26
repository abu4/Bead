from dataclasses import dataclass


@dataclass(frozen=True)
class CellSpec:
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]


CELL_SPECS = {
    "TINV": CellSpec(("in",), ("out",)),
    "TAND": CellSpec(("a", "b"), ("out",)),
    "TOR": CellSpec(("a", "b"), ("out",)),
    "TNAND": CellSpec(("a", "b"), ("out",)),
    "TNOR": CellSpec(("a", "b"), ("out",)),
    "TADD": CellSpec(("a", "b"), ("sum", "carry")),
    "TMUX": CellSpec(("negative", "zero", "positive", "select"), ("out",)),
}