import json
import sqlite3
from pathlib import Path
from typing import Any
from .node import KnowledgeNode

class KnowledgeMemory:
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._connect() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS knowledge (
                id TEXT PRIMARY KEY, title TEXT NOT NULL, content TEXT NOT NULL,
                confidence REAL NOT NULL, type TEXT NOT NULL, created_at TEXT NOT NULL,
                metadata TEXT
            )""")

    def save(self, node: KnowledgeNode, metadata: dict[str, Any] | None = None):
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO knowledge VALUES (?, ?, ?, ?, ?, ?, ?)",
                (node.id, node.title, node.content, node.confidence, node.type,
                 node.created_at, json.dumps(metadata or {})),
            )

    def get(self, node_id: str):
        with self._connect() as conn:
            row = conn.execute("SELECT id,title,content,confidence,type,created_at,metadata FROM knowledge WHERE id=?", (node_id,)).fetchone()
        if not row:
            return None
        return {"id": row[0], "title": row[1], "content": row[2], "confidence": row[3], "type": row[4], "created_at": row[5], "metadata": json.loads(row[6] or "{}")}

    def list(self, limit: int = 100):
        with self._connect() as conn:
            rows = conn.execute("SELECT id,title,content,confidence,type,created_at,metadata FROM knowledge ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [{"id": r[0], "title": r[1], "content": r[2], "confidence": r[3], "type": r[4], "created_at": r[5], "metadata": json.loads(r[6] or "{}")} for r in rows]
