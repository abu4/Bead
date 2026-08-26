from pydantic import BaseModel, Field
from typing import Any, List, Optional

class Block(BaseModel):
    id: str
    op: str
    value: Optional[Any] = None
    args: List[str] = Field(default_factory=list)

class Program(BaseModel):
    name: str = 'Tri-Scratch Program'
    blocks: List[Block] = Field(default_factory=list)

class RunResult(BaseModel):
    status: str
    output: Any = None
    ternary_code: List[str] = Field(default_factory=list)
    vm_trace: List[str] = Field(default_factory=list)
    bitnet_note: str
