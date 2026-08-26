from typing import List, Optional
from pydantic import BaseModel, Field

class Block(BaseModel):
    op: str
    value: Optional[int] = None

class Program(BaseModel):
    name: str = "Tri-Scratch Program"
    blocks: List[Block] = Field(default_factory=list)
