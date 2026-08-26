from collections.abc import Callable, Iterable
from itertools import product

from .values import Trit, coerce_trit


def truth_table(
    input_names: Iterable[str],
    operation: Callable[..., Trit | int],
) -> list[dict[str, Trit]]:
    names = list(input_names)
    if not names or len(set(names)) != len(names):
        raise ValueError("truth_table requires unique input names")
    rows = []
    for values in product(Trit, repeat=len(names)):
        inputs = dict(zip(names, values))
        output = coerce_trit(operation(*values))
        rows.append({**inputs, "output": output})
    return rows