from pathlib import Path
from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from jinja2 import Environment, FileSystemLoader, select_autoescape
from zturn.core.storage import init_db, connect
from zturn.auth.service import register as create_user, login as do_login, user_from_token
from zturn.research.loop import run_research
from zturn.knowledge.graph import add as add_knowledge, all_nodes
from zturn.circuit.model import Circuit
from zturn.circuit.simulator import simulate
from zturn.circuit.service import save_experiment, list_experiments
from zturn.history import HISTORY
from zturn.scratch.model import Program
from zturn.scratch.service import run_program, solder_to_blocks

ROOT = Path(__file__).resolve().parents[2]
WEB_DIR = ROOT / "web"
PUBLIC_DIR = ROOT / "public"
TEMPLATES = Environment(loader=FileSystemLoader(str(WEB_DIR / "templates")), autoescape=select_autoescape(["html"]))
app = FastAPI(title="Zturn Ternary Lab", version="0.1.5-beta")
app.mount("/web/static", StaticFiles(directory=WEB_DIR / "static"), name="web-static")
if (PUBLIC_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=PUBLIC_DIR / "assets"), name="assets")
init_db()

class AuthIn(BaseModel): email: str; password: str
class ResearchIn(BaseModel): question: str
class WorkspaceIn(BaseModel): name: str
class ExperimentIn(BaseModel): name: str = "Ternary Experiment"; circuit: Circuit


def page(name: str, **ctx): return TEMPLATES.get_template(name).render(**ctx)
def bearer(authorization: str | None):
    if not authorization or not authorization.lower().startswith("bearer "): return None
    return user_from_token(authorization.split(" ",1)[1].strip())
def require_user(authorization: str | None):
    user_id = bearer(authorization)
    if not user_id: raise HTTPException(401, "login required")
    return user_id

@app.get("/health")
def health(): return {"status":"ok","version":"0.1.5-beta"}
@app.get("/api/v1/system/status")
def status(): return {"name":"Zturn","version":"0.1.5-beta","features":["auth","workspace","research","circuit","game","triscratch","solder","history","bilingual"]}
@app.get("/")
def home(): return page("index.html")
@app.get("/register")
def register_page(): return page("register.html")
@app.post("/register")
def register(data: AuthIn):
    try: return {"user_id": create_user(data.email, data.password), "status":"registered"}
    except ValueError as e: raise HTTPException(400, str(e))
@app.get("/login")
def login_page(): return page("login.html")
@app.post("/login")
def login(data: AuthIn):
    token = do_login(data.email, data.password)
    if not token: raise HTTPException(401, "Invalid credentials")
    return {"access_token":token,"token_type":"bearer"}
@app.post("/workspace")
def workspace(data: WorkspaceIn, authorization: str | None = Header(default=None)):
    user_id = require_user(authorization)
    with connect() as c:
        cur = c.execute("INSERT INTO workspaces(user_id,name) VALUES(?,?)", (user_id, data.name))
        return {"id":cur.lastrowid,"name":data.name}
@app.get("/api/v1/workspaces")
def workspace_list(authorization: str | None = Header(default=None)):
    user_id = require_user(authorization)
    with connect() as c:
        rows = c.execute("SELECT id,user_id,name,created_at FROM workspaces WHERE user_id=? ORDER BY id DESC", (user_id,)).fetchall()
    return [dict(r) for r in rows]
@app.post("/research")
def research(data: ResearchIn, authorization: str | None = Header(default=None)):
    require_user(authorization)
    try: result = run_research(data.question)
    except ValueError as e: raise HTTPException(400, str(e))
    add_knowledge(data.question, result["result"])
    return result
@app.get("/knowledge")
def knowledge(): return all_nodes()
@app.post("/circuit/simulate")
def circuit_simulate(circuit: Circuit): return simulate(circuit)
@app.post("/circuit/experiments")
def circuit_experiment(data: ExperimentIn, authorization: str | None = Header(default=None)):
    user_id = require_user(authorization)
    result = simulate(data.circuit)
    return {"id":save_experiment(user_id,data.name,data.circuit,result,False),"result":result}
@app.get("/circuit/experiments")
def circuit_experiments(authorization: str | None = Header(default=None)): return list_experiments(require_user(authorization))
@app.post("/circuit/solder")
def circuit_solder(circuit: Circuit, authorization: str | None = Header(default=None)):
    user_id = require_user(authorization)
    result = simulate(circuit)
    blocks = solder_to_blocks(circuit)
    experiment_id = save_experiment(user_id,"Soldered Ternary Circuit",circuit,result,True)
    return {"experiment_id":experiment_id,"soldered":True,"blocks":blocks,"result":result}
@app.post("/scratch/run")
def scratch_run(program: Program): return run_program(program)
@app.get("/history")
def history_page(): return page("history.html", history=HISTORY)
@app.get("/docs/ternary")
def ternary_docs(): return page("history.html", history=HISTORY)
@app.get("/circuit")
def circuit_page(): return page("circuit.html")
@app.get("/scratch")
def scratch_page(): return page("scratch.html")
@app.get("/game")
def game_page(): return page("game.html")
@app.get("/api/v1/game/challenges")
def game_challenges():
    return [
      {"id":"led","title_zh":"点亮 LED","title_en":"Light the LED","target":{"POWER":1,"RESISTOR":1,"LED":1,"min_wires":2}},
      {"id":"not","title_zh":"三值 NOT","title_en":"Ternary NOT","target":{"POWER":1,"T_COMS_NOT":1,"LED":1,"min_wires":2}},
      {"id":"nand","title_zh":"三值 NAND","title_en":"Ternary NAND","target":{"POWER":1,"T_COMS_NAND":1,"LED":1,"min_wires":2}},
    ]
@app.post("/api/v1/game/verify")
def game_verify(payload: dict):
    challenge = payload.get("challenge", {})
    circuit = Circuit.model_validate(payload.get("circuit", {}))
    counts = {}
    for c in circuit.components: counts[c.type] = counts.get(c.type, 0) + 1
    target = challenge.get("target", {})
    exact = all(counts.get(k,0) == v for k,v in target.items() if k != "min_wires")
    wire_ok = len(circuit.wires) >= int(target.get("min_wires",0))
    sim = simulate(circuit)
    functional = bool(sim["powered"] and (sim["leds_on"] or target.get("T_COMS_NOT") or target.get("T_COMS_NAND")))
    return {"passed": bool(exact and wire_ok and functional), "component_counts":counts, "simulation":sim}
