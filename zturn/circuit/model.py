from pydantic import BaseModel, Field
from typing import Literal

ComponentType = Literal[
    "POWER", "GROUND", "RESISTOR", "CAPACITOR", "LED", "SWITCH", "CLOCK",
    "T_COMS_NOT", "T_COMS_NAND", "T_COMS_NOR", "T_COMS_ADD"
]

class Component(BaseModel):
    id: str
    type: ComponentType
    x: float = 0
    y: float = 0
    value: float | None = None
    state: int | None = None

class Wire(BaseModel):
    source: str
    target: str

class Circuit(BaseModel):
    components: list[Component] = Field(default_factory=list)
    wires: list[Wire] = Field(default_factory=list)
