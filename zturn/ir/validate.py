from collections import Counter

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
    for instance in module.instances:
        if not instance.cell:
            raise IRValidationError(f"instance {instance.name} has no cell type")
        unknown = set(instance.connections.values()) - known_nets
        if unknown:
            names = ", ".join(sorted(unknown))
            raise IRValidationError(f"instance {instance.name} references unknown nets: {names}")
    directions = Counter(port.direction for port in module.ports)
    if directions[Direction.OUTPUT] == 0 and directions[Direction.INPUT] == 0:
        raise IRValidationError("module must declare an input or output port")