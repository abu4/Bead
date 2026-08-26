from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from zturn.api.deps import get_runtime, get_settings
from zturn.knowledge.memory import KnowledgeMemory

app = FastAPI(title="Zturn v0.1-beta", version="0.1.0-beta")

class ResearchRequest(BaseModel):
    question: str = Field(min_length=3, max_length=5000)

@app.get("/")
def index():
    return {"name": "Zturn", "version": "0.1.0-beta", "message": "Autonomous Research Playground"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/v1/system/status")
def system_status():
    runtime = get_runtime()
    return {"running": runtime.running, "stats": runtime.stats.__dict__, "agents": list(runtime.agents.keys())}

@app.post("/api/v1/research")
def create_research(request: ResearchRequest):
    from zturn.core.models import ResearchTask
    runtime = get_runtime()
    result = runtime.submit(ResearchTask(request.question))
    return result.__dict__

@app.get("/api/v1/research/{task_id}")
def get_research(task_id: str):
    # v0.1 stores completed results in process memory; this endpoint is intentionally explicit.
    return {"task_id": task_id, "note": "Use POST /api/v1/research to execute a fresh task in v0.1."}

@app.get("/api/v1/knowledge")
def list_knowledge(limit: int = 100):
    memory = KnowledgeMemory(get_settings().db_path)
    return {"items": memory.list(limit=max(1, min(limit, 500)))}

@app.get("/api/v1/knowledge/{node_id}")
def get_knowledge(node_id: str):
    memory = KnowledgeMemory(get_settings().db_path)
    item = memory.get(node_id)
    if item is None:
        raise HTTPException(status_code=404, detail="knowledge node not found")
    return item

from web.server_mount import mount_web
mount_web(app)
