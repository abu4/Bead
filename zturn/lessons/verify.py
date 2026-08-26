from dataclasses import dataclass

from zturn.ir import CircuitIR, SimulationError, simulate
from zturn.rtl import parse

from .catalog import Lesson


@dataclass(frozen=True)
class VerificationResult:
    lesson_id: str
    passed: bool
    rows: tuple[dict[str, object], ...]
    rtl_rows: tuple[dict[str, object], ...]
    equivalent: bool


def _verify_target(target: CircuitIR, lesson: Lesson) -> tuple[dict[str, object], ...]:
    rows = []
    for inputs, expected in zip(lesson.input_vectors, lesson.expected_outputs):
        try:
            actual = simulate(target, inputs)
            passed = dict(actual) == expected
            row = {"inputs": inputs, "expected": expected, "actual": dict(actual), "passed": passed}
        except SimulationError as exc:
            passed = False
            row = {"inputs": inputs, "expected": expected, "error": str(exc), "passed": False}
        rows.append(row)
    return tuple(rows)


def verify_lesson(lesson: Lesson, circuit: CircuitIR | None = None, rtl_source: str | None = None) -> VerificationResult:
    circuit_rows = _verify_target(circuit or lesson.circuit, lesson)
    try:
        rtl_target = parse(rtl_source or lesson.rtl_source)
        rtl_rows = _verify_target(rtl_target, lesson)
    except ValueError as exc:
        rtl_rows = tuple({"error": str(exc), "passed": False} for _ in lesson.input_vectors)
    equivalent = all(
        circuit_row.get("actual") == rtl_row.get("actual")
        and circuit_row.get("passed")
        and rtl_row.get("passed")
        for circuit_row, rtl_row in zip(circuit_rows, rtl_rows)
    )
    passed = all(row["passed"] for row in circuit_rows) and all(row["passed"] for row in rtl_rows) and equivalent
    return VerificationResult(lesson.id, passed, circuit_rows, rtl_rows, equivalent)