import pytest

from zturn.ir import Direction, SimulationError, simulate
from zturn.lessons import get_lesson
from zturn.rtl import RtlSyntaxError, parse


def test_not_rtl_fixture_parses_and_simulates():
    circuit = parse(get_lesson("ternary-not-01").rtl_source)
    assert circuit.module.name == "ternary_not"
    assert [port.direction for port in circuit.module.ports] == [Direction.INPUT, Direction.OUTPUT]
    assert simulate(circuit, {"a": -1})["y"] == 1


def test_parser_rejects_unsupported_rtl():
    with pytest.raises(RtlSyntaxError, match="missing NOT assignment"):
        parse("module bad(a, y); input trit a; output trit y; assign y = a; endmodule")


def test_parser_rejects_wrong_port_direction():
    with pytest.raises(RtlSyntaxError, match="input to an output"):
        parse("module bad(a, y); output trit a; input trit y; assign y = NOT(a); endmodule")