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