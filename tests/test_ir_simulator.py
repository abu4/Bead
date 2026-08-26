import pytest

from zturn.ir import CircuitIR, Direction, Instance, Module, Net, Port, SimulationError, simulate
from zturn.ternary import Trit


def not_circuit():
    return CircuitIR.v1(Module(
        name="not_gate",
        ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)),
        instances=(Instance("inv", "TINV", {"in": "a", "out": "y"}),),
    ))


def test_ir_simulator_evaluates_not():
    circuit = not_circuit()
    assert simulate(circuit, {"a": -1}) == {"y": Trit.POSITIVE}
    assert simulate(circuit, {"a": 0}) == {"y": Trit.ZERO}
    assert simulate(circuit, {"a": 1}) == {"y": Trit.NEGATIVE}


def test_ir_simulator_evaluates_dependency_order():
    circuit = CircuitIR.v1(Module(
        name="double_not",
        ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)),
        nets=(Net("n1"),),
        instances=(
            Instance("second", "TINV", {"in": "n1", "out": "y"}),
            Instance("first", "TINV", {"in": "a", "out": "n1"}),
        ),
    ))
    assert simulate(circuit, {"a": -1}) == {"y": Trit.NEGATIVE}


def test_ir_simulator_reports_bad_input_and_cycle():
    with pytest.raises(SimulationError, match="missing input"):
        simulate(not_circuit(), {})
    with pytest.raises(SimulationError, match="non-input"):
        simulate(not_circuit(), {"a": 0, "y": 0})
    cyclic = CircuitIR.v1(Module(
        name="cycle",
        ports=(Port("y", Direction.OUTPUT),),
        nets=(Net("a"), Net("b")),
        instances=(Instance("one", "TINV", {"in": "b", "out": "a"}), Instance("two", "TINV", {"in": "a", "out": "b"})),
    ))
    with pytest.raises(SimulationError, match="cycle"):
        simulate(cyclic, {})


def test_ir_simulator_supports_add_with_sum_and_carry():
    circuit = CircuitIR.v1(Module(
        name="adder",
        ports=(Port("a", Direction.INPUT), Port("b", Direction.INPUT), Port("sum", Direction.OUTPUT), Port("carry", Direction.OUTPUT)),
        instances=(Instance("add", "TADD", {"a": "a", "b": "b", "sum": "sum", "carry": "carry"}),),
    ))
    assert simulate(circuit, {"a": 1, "b": 1}) == {"sum": -1, "carry": 1}


def test_ir_simulator_supports_three_way_mux():
    circuit = CircuitIR.v1(Module(
        name="mux",
        ports=(Port("negative", Direction.INPUT), Port("zero", Direction.INPUT), Port("positive", Direction.INPUT), Port("select", Direction.INPUT), Port("out", Direction.OUTPUT)),
        instances=(Instance("mux0", "TMUX", {"negative": "negative", "zero": "zero", "positive": "positive", "select": "select", "out": "out"}),),
    ))
    assert simulate(circuit, {"negative": -1, "zero": 0, "positive": 1, "select": -1}) == {"out": -1}