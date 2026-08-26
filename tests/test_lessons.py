from zturn.ir import Direction, Instance, Module, Port, CircuitIR
from zturn.lessons import get_lesson, list_lessons, verify_lesson


def test_ternary_not_lesson_is_complete():
    lesson = get_lesson("ternary-not-01")
    assert "assign y = NOT(a);" in lesson.rtl_source
    result = verify_lesson(lesson)
    assert result.passed is True
    assert len(result.rows) == 3
    assert all(row["passed"] for row in result.rows)


def test_lesson_reports_the_failing_vector():
    lesson = get_lesson("ternary-not-01")
    broken = CircuitIR.v1(Module(
        name="broken",
        ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)),
        instances=(Instance("inv", "TAND", {"a": "a", "b": "a", "out": "y"}),),
    ))
    result = verify_lesson(lesson, broken)
    assert result.passed is False
    assert any(not row["passed"] for row in result.rows)


def test_lesson_catalog_is_discoverable():
    assert [lesson.id for lesson in list_lessons()] == ["ternary-not-01"]