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
    with pytest.raises(RtlSyntaxError, match="inputs to an output"):
        parse("module bad(a, y); output trit a; input trit y; assign y = NOT(a); endmodule")


def test_parser_supports_nand_and_nor():
    for operation, expected in (("NAND", 0), ("NOR", -1)):
        source = f"module gate(a, b, y); input trit a; input trit b; output trit y; assign y = {operation}(a, b); endmodule"
        circuit = parse(source)
        assert simulate(circuit, {"a": 0, "b": 1})["y"] == expected


def test_parser_rejects_wrong_gate_arity():
    with pytest.raises(RtlSyntaxError, match="requires exactly 2 inputs"):
        parse("module bad(a, y); input trit a; output trit y; assign y = NAND(a); endmodule")


def test_parser_supports_add_multi_output():
    source = "module add(a, b, sum, carry); input trit a; input trit b; output trit sum; output trit carry; assign {sum, carry} = ADD(a, b); endmodule"
    circuit = parse(source)
    assert simulate(circuit, {"a": 1, "b": 1}) == {"sum": -1, "carry": 1}


def test_parser_supports_three_way_mux():
    source = "module mux(negative, zero, positive, select, y); input trit negative; input trit zero; input trit positive; input trit select; output trit y; assign y = MUX(negative, zero, positive, select); endmodule"
    circuit = parse(source)
    assert simulate(circuit, {"negative": -1, "zero": 0, "positive": 1, "select": 1}) == {"y": 1}