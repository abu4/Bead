from typing import List, Optional
from pydantic import BaseModel, Field

class Component(BaseModel):
    id: str
    type: str
    value: Optional[float] = None
    x: float = 0
    y: float = 0
    orientation: float = 0

class Wire(BaseModel):
    source: str
    target: str

class Circuit(BaseModel):
    components: List[Component] = Field(default_factory=list)
    wires: List[Wire] = Field(default_factory=list)
