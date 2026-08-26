from collections import Counter

from .cells import CELL_SPECS
from .model import CircuitIR, Direction


class IRValidationError(ValueError):
    pass


def validate(circuit: CircuitIR) -> None:
    module = circuit.module
    if circuit.schema_version != "zturn.ir.v1":
        raise IRValidationError(f"unsupported IR schema: {circuit.schema_version}")
    if not module.name:
        raise IRValidationError("module name is required")
    port_names = [port.name for port in module.ports]
    if not all(port_names) or len(port_names) != len(set(port_names)):
        raise IRValidationError("module port names must be unique and non-empty")
    net_names = [net.name for net in module.nets]
    if not all(net_names) or len(net_names) != len(set(net_names)):
        raise IRValidationError("net names must be unique and non-empty")
    instance_names = [instance.name for instance in module.instances]
    if not all(instance_names) or len(instance_names) != len(set(instance_names)):
        raise IRValidationError("instance names must be unique and non-empty")
    known_nets = set(net_names) | set(port_names)
    if set(net_names) & set(port_names):
        raise IRValidationError("ports and internal nets must not share names")
    port_directions = {port.name: port.direction for port in module.ports}
    driven_nets: dict[str, str] = {}
    for instance in module.instances:
        if not instance.cell:
            raise IRValidationError(f"instance {instance.name} has no cell type")
        spec = CELL_SPECS.get(instance.cell)
        if spec is None:
            raise IRValidationError(f"unsupported cell: {instance.cell}")
        pins = set(instance.connections)
        expected_pins = set(spec.inputs) | set(spec.outputs)
        if pins != expected_pins:
            missing = expected_pins - pins
            extra = pins - expected_pins
            detail = []
            if missing:
                detail.append(f"missing pins: {', '.join(sorted(missing))}")
            if extra:
                detail.append(f"unknown pins: {', '.join(sorted(extra))}")
            raise IRValidationError(f"instance {instance.name} {'; '.join(detail)}")
        unknown = set(instance.connections.values()) - known_nets
        if unknown:
            names = ", ".join(sorted(unknown))
            raise IRValidationError(f"instance {instance.name} references unknown nets: {names}")
        for pin in spec.outputs:
            net = instance.connections[pin]
            if port_directions.get(net) == Direction.INPUT:
                raise IRValidationError(f"input port cannot be driven: {net}")
            if net in driven_nets:
                raise IRValidationError(f"multiple drivers for net: {net}")
            driven_nets[net] = instance.name
    directions = Counter(port.direction for port in module.ports)
    if directions[Direction.OUTPUT] == 0 and directions[Direction.INPUT] == 0:
        raise IRValidationError("module must declare an input or output port")