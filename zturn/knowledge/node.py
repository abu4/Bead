from dataclasses import dataclass, field
from datetime import datetime, timezone
import uuid

@dataclass
class KnowledgeNode:
    title: str
    content: str
    confidence: float
    type: str = "discovery"
    id: str = field(default_factory=lambda: f"K-{uuid.uuid4().hex[:10]}")
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
