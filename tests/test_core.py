import pytest
from pydantic import ValidationError
from zturn.circuit.model import Circuit, Component, Wire
from zturn.circuit.simulator import simulate
from zturn.scratch.bitnet_demo import ternary_dot
from zturn.scratch.model import Program, Block
from zturn.scratch.service import run_program, solder_to_blocks

def test_led_reachable():
    c=Circuit(components=[Component(id="p",type="POWER"),Component(id="r",type="RESISTOR"),Component(id="l",type="LED")], wires=[Wire(source="p",target="r"),Wire(source="r",target="l")])
    assert simulate(c)["leds_on"] == ["l"]

def test_unconnected_led_is_off():
    c=Circuit(components=[Component(id="p",type="POWER"),Component(id="l",type="LED")])
    assert simulate(c)["leds_on"] == []

def test_ternary_not_propagates_negative_signal():
    c=Circuit(
        components=[Component(id="p",type="POWER"), Component(id="n",type="T_COMS_NOT"), Component(id="l",type="LED")],
        wires=[Wire(source="p",target="n"), Wire(source="n",target="l")],
    )
    result = simulate(c)
    assert result["signals"]["n"] == -1
    assert result["leds_on"] == ["l"]

def test_triscratch():
    p=Program(name="t",blocks=[Block(op="TRIT",value=1),Block(op="TRIT",value=1),Block(op="ADD"),Block(op="PRINT")])
    assert run_program(p)["result"]["output"] == [1]

def test_solder_bridge():
    c=Circuit(components=[Component(id="p",type="POWER"),Component(id="l",type="LED")],wires=[Wire(source="p",target="l")])
    ops=solder_to_blocks(c)
    assert ops[0]["op"]=="SOLDER"
    assert any(x["op"]=="BOARD_RUN" for x in ops)

def test_bitnet_demo():
    assert ternary_dot([1,0,-1],[1,1,-1]) == 2

def test_circuit_rejects_duplicate_component_ids():
    with pytest.raises(ValidationError):
        Circuit(components=[Component(id="same",type="POWER"), Component(id="same",type="LED")])

def test_circuit_rejects_self_wire():
    with pytest.raises(ValidationError):
        Circuit(components=[Component(id="p",type="POWER")], wires=[Wire(source="p",target="p")])

def test_circuit_rejects_duplicate_wires():
    with pytest.raises(ValidationError):
        Circuit(
            components=[Component(id="p",type="POWER"), Component(id="l",type="LED")],
            wires=[Wire(source="p",target="l"), Wire(source="p",target="l")],
        )
