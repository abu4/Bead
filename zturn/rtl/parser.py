import re

from zturn.ir import CircuitIR, Direction, Instance, Module, Port, validate


class RtlSyntaxError(ValueError):
    pass


_MODULE = re.compile(r"module\s+(?P<name>[A-Za-z_]\w*)\s*\((?P<ports>[^)]*)\)\s*;(?P<body>.*)endmodule\s*", re.S)
_DECLARATION = re.compile(r"(?P<direction>input|output)\s+trit\s+(?P<name>[A-Za-z_]\w*)\s*;")
_ASSIGN = re.compile(r"assign\s+(?P<output>[A-Za-z_]\w*)\s*=\s*(?P<op>NOT|NAND|NOR)\s*\(\s*(?P<inputs>[^)]*)\)\s*;")


def _match_all(pattern: re.Pattern[str], body: str, description: str) -> list[re.Match[str]]:
    matches = list(pattern.finditer(body))
    if not matches:
        raise RtlSyntaxError(f"missing {description}")
    return matches


def parse(source: str) -> CircuitIR:
    match = _MODULE.fullmatch(source.strip())
    if match is None:
        raise RtlSyntaxError("expected one module ending with endmodule")
    port_names = [name.strip() for name in match.group("ports").split(",") if name.strip()]
    if not port_names or len(port_names) != len(set(port_names)):
        raise RtlSyntaxError("module must declare unique ports")
    body = match.group("body")
    declarations = _match_all(_DECLARATION, body, "port declarations")
    declared = {item.group("name"): item.group("direction") for item in declarations}
    if set(declared) != set(port_names):
        raise RtlSyntaxError("module header and declarations must contain the same ports")
    assignments = _match_all(_ASSIGN, body, "NOT assignment")
    if len(assignments) != 1:
        raise RtlSyntaxError("the first RTL parser supports exactly one assign")
    remainder = _ASSIGN.sub("", _DECLARATION.sub("", body)).strip()
    if remainder:
        raise RtlSyntaxError(f"unsupported RTL syntax: {remainder}")
    assignment = assignments[0]
    output_name, operation = assignment.group("output"), assignment.group("op")
    input_names = [name.strip() for name in assignment.group("inputs").split(",") if name.strip()]
    expected_count = 1 if operation == "NOT" else 2
    if len(input_names) != expected_count:
        raise RtlSyntaxError(f"{operation} requires exactly {expected_count} inputs")
    if declared.get(output_name) != "output" or any(declared.get(name) != "input" for name in input_names):
        raise RtlSyntaxError(f"{operation} assignment must connect inputs to an output")
    input_pins = ("in",) if operation == "NOT" else ("a", "b")
    connections = dict(zip(input_pins, input_names))
    connections["out"] = output_name
    cell = "TINV" if operation == "NOT" else f"T{operation}"
    module = Module(
        name=match.group("name"),
        ports=tuple(Port(name, Direction(declared[name])) for name in port_names),
        instances=(Instance("gate0", cell, connections),),
    )
    circuit = CircuitIR.v1(module)
    validate(circuit)
    return circuit