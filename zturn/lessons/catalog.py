from dataclasses import dataclass

from zturn.ir import CircuitIR, Direction, Instance, Module, Port


@dataclass(frozen=True)
class Lesson:
    id: str
    title: str
    objective: str
    circuit: CircuitIR
    rtl_source: str
    input_vectors: tuple[dict[str, int], ...]
    expected_outputs: tuple[dict[str, int], ...]


def ternary_not_lesson() -> Lesson:
    circuit = CircuitIR.v1(Module(
        name="ternary_not",
        ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)),
        instances=(Instance("inv", "TINV", {"in": "a", "out": "y"}),),
    ))
    return Lesson(
        id="ternary-not-01",
        title="认识三值 NOT",
        objective="观察 -1、0、+1 经过三值非门后的变化。",
        circuit=circuit,
        rtl_source="""module ternary_not(a, y);\n  input trit a;\n  output trit y;\n  assign y = NOT(a);\nendmodule\n""",
        input_vectors=({"a": -1}, {"a": 0}, {"a": 1}),
        expected_outputs=({"y": 1}, {"y": 0}, {"y": -1}),
    )


LESSONS = {"ternary-not-01": ternary_not_lesson}


def get_lesson(lesson_id: str) -> Lesson:
    try:
        return LESSONS[lesson_id]()
    except KeyError as exc:
        raise KeyError(f"unknown lesson: {lesson_id}") from exc


def list_lessons() -> tuple[Lesson, ...]:
    return tuple(factory() for factory in LESSONS.values())