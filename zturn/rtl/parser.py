import re

from zturn.ir import CircuitIR, Direction, Instance, Module, Port, validate


class RtlSyntaxError(ValueError):
    pass


_MODULE = re.compile(r"module\s+(?P<name>[A-Za-z_]\w*)\s*\((?P<ports>[^)]*)\)\s*;(?P<body>.*)endmodule\s*", re.S)
_DECLARATION = re.compile(r"(?P<direction>input|output)\s+trit\s+(?P<name>[A-Za-z_]\w*)\s*;")
_ASSIGN = re.compile(r"assign\s+(?P<output>[A-Za-z_]\w*)\s*=\s*NOT\s*\(\s*(?P<input>[A-Za-z_]\w*)\s*\)\s*;")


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
    output_name, input_name = assignment.group("output"), assignment.group("input")
    if declared.get(input_name) != "input" or declared.get(output_name) != "output":
        raise RtlSyntaxError("NOT assignment must connect an input to an output")
    module = Module(
        name=match.group("name"),
        ports=tuple(Port(name, Direction(declared[name])) for name in port_names),
        instances=(Instance("not0", "TINV", {"in": input_name, "out": output_name}),),
    )
    circuit = CircuitIR.v1(module)
    validate(circuit)
    return circuit