from dataclasses import asdict
from typing import Any

from .model import CircuitIR, Direction, Instance, Module, Net, Port


def to_dict(circuit: CircuitIR) -> dict[str, Any]:
    data = asdict(circuit)
    data["module"]["ports"] = [{"name": port.name, "direction": port.direction.value} for port in circuit.module.ports]
    return data


def from_dict(data: dict[str, Any]) -> CircuitIR:
    module_data = data["module"]
    module = Module(
        name=module_data["name"],
        ports=tuple(Port(item["name"], Direction(item["direction"])) for item in module_data["ports"]),
        nets=tuple(Net(item["name"]) for item in module_data["nets"]),
        instances=tuple(Instance(item["name"], item["cell"], dict(item.get("connections", {}))) for item in module_data["instances"]),
    )
    return CircuitIR(schema_version=data["schema_version"], module=module)