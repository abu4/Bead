from zturn.circuit.model import Circuit, Component, Wire
from zturn.circuit.simulator import simulate

circuit = Circuit(components=[
    Component(id="p", type="POWER"),
    Component(id="r", type="RESISTOR"),
    Component(id="l", type="LED"),
], wires=[Wire(source="p", target="r"), Wire(source="r", target="l")])
print(simulate(circuit))
