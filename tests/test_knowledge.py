from pathlib import Path
from tempfile import TemporaryDirectory
from zturn.knowledge.memory import KnowledgeMemory
from zturn.knowledge.node import KnowledgeNode

def test_memory_roundtrip():
    with TemporaryDirectory() as td:
        m = KnowledgeMemory(str(Path(td)/"db.sqlite"))
        node = KnowledgeNode("title", "content", 0.9)
        m.save(node)
        assert m.get(node.id)["title"] == "title"
