from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
import uuid


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()

@dataclass
class ResearchTask:
    question: str
    id: str = field(default_factory=lambda: f"R-{uuid.uuid4().hex[:10]}")
    status: str = "created"
    created_at: str = field(default_factory=utcnow)
    plan: list[str] = field(default_factory=list)
    iterations: int = 0

@dataclass
class ResearchResult:
    task_id: str
    status: str
    answer: str
    score: float
    evidence: list[dict[str, Any]]
    knowledge_ids: list[str] = field(default_factory=list)
