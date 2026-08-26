from collections import defaultdict, deque
from collections.abc import Mapping

from zturn.ternary import Trit, ternary_add, ternary_and, ternary_nand, ternary_nor, ternary_not, ternary_or, ternary_mux

from .model import CircuitIR, Direction, Instance


class SimulationError(ValueError):
    pass


CELL_INPUTS: dict[str, tuple[str, ...]] = {
    "TINV": ("in",),
    "TAND": ("a", "b"),
    "TOR": ("a", "b"),
    "TNAND": ("a", "b"),
    "TNOR": ("a", "b"),
    "TADD": ("a", "b"),
    "TMUX": ("negative", "zero", "positive", "select"),
}
CELL_OUTPUTS: dict[str, tuple[str, ...]] = {"TADD": ("sum", "carry"), "TMUX": ("out",), "TINV": ("out",), "TAND": ("out",), "TOR": ("out",), "TNAND": ("out",), "TNOR": ("out",)}


def _cell_output(cell: str, inputs: list[Trit]) -> Trit:
    if cell == "TINV":
        return ternary_not(inputs[0])
    if cell == "TAND":
        return ternary_and(inputs)
    if cell == "TOR":
        return ternary_or(inputs)
    if cell == "TNAND":
        return ternary_nand(inputs)
    if cell == "TNOR":
        return ternary_nor(inputs)
    raise SimulationError(f"unsupported cell: {cell}")


def _validate_inputs(circuit: CircuitIR, inputs: Mapping[str, Trit | int]) -> dict[str, Trit]:
    ports = {port.name: port for port in circuit.module.ports}
    unknown = set(inputs) - set(ports)
    if unknown:
        raise SimulationError(f"unknown input ports: {', '.join(sorted(unknown))}")
    non_inputs = {name for name in inputs if ports[name].direction != Direction.INPUT}
    if non_inputs:
        raise SimulationError(f"cannot drive non-input ports: {', '.join(sorted(non_inputs))}")
    missing = {name for name, port in ports.items() if port.direction == Direction.INPUT} - set(inputs)
    if missing:
        raise SimulationError(f"missing input ports: {', '.join(sorted(missing))}")
    return {name: Trit.from_int(value) for name, value in inputs.items()}


def _cell_outputs(cell: str, inputs: list[Trit]) -> dict[str, Trit]:
    if cell == "TADD":
        result = ternary_add(inputs[0], inputs[1])
        return {"sum": result.sum, "carry": result.carry}
    if cell == "TMUX":
        return {"out": ternary_mux(*inputs)}
    return {"out": _cell_output(cell, inputs)}


def _ordered_instances(instances: tuple[Instance, ...]) -> list[Instance]:
    producers: dict[str, Instance] = {}
    for instance in instances:
        for pin, net in instance.connections.items():
            if pin in CELL_OUTPUTS.get(instance.cell, ("out",)):
                if net in producers:
                    raise SimulationError(f"multiple drivers for net: {net}")
                producers[net] = instance
    dependencies: dict[str, set[str]] = {instance.name: set() for instance in instances}
    dependents: dict[str, set[str]] = defaultdict(set)
    by_name = {instance.name: instance for instance in instances}
    for instance in instances:
        for pin in CELL_INPUTS.get(instance.cell, ()):
            net = instance.connections.get(pin)
            if net is None:
                raise SimulationError(f"instance {instance.name} is missing pin: {pin}")
            producer = producers.get(net)
            if producer is not None:
                dependencies[instance.name].add(producer.name)
                dependents[producer.name].add(instance.name)
    ready = deque(sorted(name for name, deps in dependencies.items() if not deps))
    ordered = []
    while ready:
        name = ready.popleft()
        ordered.append(by_name[name])
        for dependent in sorted(dependents[name]):
            dependencies[dependent].remove(name)
            if not dependencies[dependent]:
                ready.append(dependent)
    if len(ordered) != len(instances):
        raise SimulationError("combinational cycle detected")
    return ordered


def simulate(circuit: CircuitIR, inputs: Mapping[str, Trit | int]) -> dict[str, Trit]:
    provided = _validate_inputs(circuit, inputs)
    module = circuit.module
    signals = dict(provided)
    for instance in _ordered_instances(module.instances):
        if instance.cell not in CELL_INPUTS:
            raise SimulationError(f"unsupported cell: {instance.cell}")
        values = [signals[instance.connections[pin]] for pin in CELL_INPUTS[instance.cell]]
        outputs = _cell_outputs(instance.cell, values)
        for pin, value in outputs.items():
            output_net = instance.connections.get(pin)
            if output_net is None:
                raise SimulationError(f"instance {instance.name} is missing pin: {pin}")
            signals[output_net] = value
    outputs = {}
    for port in module.ports:
        if port.direction == Direction.OUTPUT:
            if port.name not in signals:
                raise SimulationError(f"output port is undriven: {port.name}")
            outputs[port.name] = signals[port.name]
    return outputs