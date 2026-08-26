from typing import List, Optional
from pydantic import BaseModel, Field

class Block(BaseModel):
    op: str = Field(min_length=1, max_length=32)
    value: Optional[int] = None

class Program(BaseModel):
    name: str = Field(default="Tri-Scratch Program", max_length=128)
    blocks: List[Block] = Field(default_factory=list, max_length=1000)
