import re

from zturn.ir import CircuitIR, Direction, Instance, Module, Port, validate


class RtlSyntaxError(ValueError):
    pass


_MODULE = re.compile(r"module\s+(?P<name>[A-Za-z_]\w*)\s*\((?P<ports>[^)]*)\)\s*;(?P<body>.*)endmodule\s*", re.S)
_DECLARATION = re.compile(r"(?P<direction>input|output)\s+trit\s+(?P<name>[A-Za-z_]\w*)\s*;")
_ASSIGN = re.compile(r"assign\s+(?P<outputs>\{[^}]+\}|[A-Za-z_]\w*)\s*=\s*(?P<op>NOT|NAND|NOR|ADD|MUX)\s*\(\s*(?P<inputs>[^)]*)\)\s*;")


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
    raw_outputs, operation = assignment.group("outputs"), assignment.group("op")
    output_names = [name.strip() for name in raw_outputs.strip("{}").split(",") if name.strip()]
    input_names = [name.strip() for name in assignment.group("inputs").split(",") if name.strip()]
    expected_inputs = {"NOT": 1, "NAND": 2, "NOR": 2, "ADD": 2, "MUX": 4}[operation]
    expected_outputs = 2 if operation == "ADD" else 1
    if len(input_names) != expected_inputs:
        raise RtlSyntaxError(f"{operation} requires exactly {expected_inputs} inputs")
    if len(output_names) != expected_outputs:
        raise RtlSyntaxError(f"{operation} requires exactly {expected_outputs} outputs")
    if any(declared.get(name) != "output" for name in output_names) or any(declared.get(name) != "input" for name in input_names):
        raise RtlSyntaxError(f"{operation} assignment must connect inputs to an output")
    input_pins = {"NOT": ("in",), "NAND": ("a", "b"), "NOR": ("a", "b"), "ADD": ("a", "b"), "MUX": ("negative", "zero", "positive", "select")}[operation]
    output_pins = ("sum", "carry") if operation == "ADD" else ("out",)
    connections = dict(zip(input_pins, input_names)) | dict(zip(output_pins, output_names))
    cell = "TINV" if operation == "NOT" else f"T{operation}"
    module = Module(
        name=match.group("name"),
        ports=tuple(Port(name, Direction(declared[name])) for name in port_names),
        instances=(Instance("gate0", cell, connections),),
    )
    circuit = CircuitIR.v1(module)
    validate(circuit)
    return circuit