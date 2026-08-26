from dataclasses import dataclass, field
from enum import Enum


class Direction(str, Enum):
    INPUT = "input"
    OUTPUT = "output"
    INOUT = "inout"


@dataclass(frozen=True)
class Port:
    name: str
    direction: Direction


@dataclass(frozen=True)
class Net:
    name: str


@dataclass(frozen=True)
class Instance:
    name: str
    cell: str
    connections: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Module:
    name: str
    ports: tuple[Port, ...] = ()
    nets: tuple[Net, ...] = ()
    instances: tuple[Instance, ...] = ()


@dataclass(frozen=True)
class CircuitIR:
    schema_version: str
    module: Module

    @classmethod
    def v1(cls, module: Module) -> "CircuitIR":
        return cls(schema_version="zturn.ir.v1", module=module)