from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator

ComponentType = Literal[
    "POWER", "GROUND", "RESISTOR", "CAPACITOR", "LED", "SWITCH", "CLOCK",
    "T_COMS_NOT", "T_COMS_NAND", "T_COMS_NOR", "T_COMS_ADD",
]

class Component(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_.:-]+$")
    type: ComponentType
    value: Optional[float] = None
    x: float = 0
    y: float = 0
    orientation: float = 0

class Wire(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str = Field(min_length=1, max_length=64)
    target: str = Field(min_length=1, max_length=64)

class Circuit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    components: List[Component] = Field(default_factory=list, max_length=1000)
    wires: List[Wire] = Field(default_factory=list, max_length=2000)

    @model_validator(mode="after")
    def validate_topology(self):
        component_ids = [component.id for component in self.components]
        if len(component_ids) != len(set(component_ids)):
            raise ValueError("component IDs must be unique")
        known_ids = set(component_ids)
        for wire in self.wires:
            if wire.source not in known_ids or wire.target not in known_ids:
                raise ValueError("wire endpoints must reference existing components")
            if wire.source == wire.target:
                raise ValueError("self-wires are not allowed")
        return self
