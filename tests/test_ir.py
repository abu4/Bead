import pytest

from zturn.ir import CircuitIR, Direction, IRValidationError, Instance, Module, Net, Port, from_dict, to_dict, validate


def not_ir():
    return CircuitIR.v1(Module(
        name="ternary_not",
        ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)),
        nets=(Net("n1"),),
        instances=(Instance("inv", "TINV", {"in": "a", "out": "y"}),),
    ))


def test_ir_validates_and_round_trips():
    circuit = not_ir()
    validate(circuit)
    assert from_dict(to_dict(circuit)) == circuit


def test_ir_rejects_unknown_connection_net():
    circuit = CircuitIR.v1(Module(
        name="bad",
        ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)),
        instances=(Instance("inv", "TINV", {"in": "missing", "out": "y"}),),
    ))
    with pytest.raises(IRValidationError, match="unknown nets"):
        validate(circuit)


def test_ir_rejects_duplicate_instance_names():
    circuit = CircuitIR.v1(Module(
        name="bad",
        ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)),
        instances=(Instance("inv", "TINV"), Instance("inv", "TINV")),
    ))
    with pytest.raises(IRValidationError, match="instance names"):
        validate(circuit)


def test_ir_rejects_invalid_cell_pins_and_multiple_drivers():
    cases = [
        Module(name="bad", ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)), instances=(Instance("inv", "TINV", {"in": "a"}),)),
        Module(name="bad", ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)), instances=(Instance("inv", "TINV", {"in": "a", "out": "y", "extra": "y"}),)),
        Module(name="bad", ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)), instances=(Instance("one", "TINV", {"in": "a", "out": "y"}), Instance("two", "TINV", {"in": "a", "out": "y"}))),
    ]
    for module in cases:
        with pytest.raises(IRValidationError):
            validate(CircuitIR.v1(module))


def test_ir_rejects_driving_an_input_port():
    circuit = CircuitIR.v1(Module(
        name="bad",
        ports=(Port("a", Direction.INPUT), Port("y", Direction.OUTPUT)),
        instances=(Instance("inv", "TINV", {"in": "y", "out": "a"}),),
    ))
    with pytest.raises(IRValidationError, match="input port cannot be driven"):
        validate(circuit)