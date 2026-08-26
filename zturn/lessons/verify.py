from dataclasses import dataclass

from zturn.ir import CircuitIR, SimulationError, simulate

from .catalog import Lesson


@dataclass(frozen=True)
class VerificationResult:
    lesson_id: str
    passed: bool
    rows: tuple[dict[str, object], ...]


def verify_lesson(lesson: Lesson, circuit: CircuitIR | None = None) -> VerificationResult:
    target = circuit or lesson.circuit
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
    return VerificationResult(lesson.id, all(row["passed"] for row in rows), tuple(rows))