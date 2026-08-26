from pathlib import Path
from fastapi import Cookie, FastAPI, HTTPException, Header, Response
from fastapi.responses import HTMLResponse
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from jinja2 import Environment, FileSystemLoader, select_autoescape
from zturn.core.storage import init_db, connect
from zturn.auth.service import register as create_user, login as do_login, logout as do_logout, user_from_token
from zturn.research.loop import run_research
from zturn.knowledge.graph import add as add_knowledge, all_nodes
from zturn.circuit.model import Circuit
from zturn.circuit.simulator import simulate
from zturn.circuit.service import save_experiment, list_experiments, get_experiment
from zturn.history import HISTORY
from zturn.scratch.model import Program
from zturn.scratch.service import run_program, solder_to_blocks
from zturn.ir import IRValidationError, SimulationError, from_dict, to_dict, validate
from zturn.lessons import get_lesson, list_lessons, verify_lesson

ROOT = Path(__file__).resolve().parents[2]
WEB_DIR = ROOT / "web"
PUBLIC_DIR = ROOT / "public"
TEMPLATES = Environment(loader=FileSystemLoader(str(WEB_DIR / "templates")), autoescape=select_autoescape(["html"]))
app = FastAPI(title="Zturn Ternary Lab", version="0.1.5-beta")

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'"
        return response

app.add_middleware(SecurityHeadersMiddleware)
app.mount("/web/static", StaticFiles(directory=WEB_DIR / "static"), name="web-static")
if (PUBLIC_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=PUBLIC_DIR / "assets"), name="assets")
init_db()

class AuthIn(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=1024)
class ResearchIn(BaseModel): question: str = Field(min_length=1, max_length=1000)
class WorkspaceIn(BaseModel): name: str = Field(min_length=1, max_length=128)
class ExperimentIn(BaseModel):
    name: str = Field(default="Ternary Experiment", min_length=1, max_length=128)
    circuit: Circuit
class GameVerifyIn(BaseModel):
    challenge_id: str | None = Field(default=None, min_length=1, max_length=32)
    challenge: dict = Field(default_factory=dict)
    circuit: Circuit
class LessonVerifyIn(BaseModel):
    circuit: dict
    rtl_source: str | None = None

CHALLENGES = {
    "led": {"POWER": 1, "RESISTOR": 1, "LED": 1, "min_wires": 2},
    "not": {"POWER": 1, "T_COMS_NOT": 1, "LED": 1, "min_wires": 2},
    "nand": {"POWER": 1, "T_COMS_NAND": 1, "LED": 1, "min_wires": 2},
}


def page(name: str, **ctx): return HTMLResponse(TEMPLATES.get_template(name).render(**ctx))
def bearer(authorization: str | None):
    if not authorization or not authorization.lower().startswith("bearer "): return None
    return user_from_token(authorization.split(" ",1)[1].strip())
def require_user(authorization: str | None, session: str | None = None):
    user_id = bearer(authorization) or user_from_token(session)
    if not user_id: raise HTTPException(401, "login required")
    return user_id

@app.get("/health")
def health(): return {"status":"ok","version":"0.1.5-beta"}
@app.get("/api/v1/system/status")
def status(): return {"name":"Zturn","version":"0.1.5-beta","features":["auth","workspace","research","circuit","game","triscratch","solder","history","bilingual"]}
@app.get("/api/v1/lessons")
def lessons():
    return [{"id": lesson.id, "title": lesson.title, "objective": lesson.objective} for lesson in list_lessons()]
@app.get("/api/v1/lessons/{lesson_id}")
def lesson_detail(lesson_id: str):
    try:
        lesson = get_lesson(lesson_id)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    return {"id": lesson.id, "title": lesson.title, "objective": lesson.objective, "circuit": to_dict(lesson.circuit), "rtl_source": lesson.rtl_source, "input_vectors": lesson.input_vectors, "expected_outputs": lesson.expected_outputs}
@app.post("/api/v1/lessons/{lesson_id}/verify")
def lesson_verify(lesson_id: str, data: LessonVerifyIn):
    try:
        lesson = get_lesson(lesson_id)
        circuit = from_dict(data.circuit)
        validate(circuit)
        result = verify_lesson(lesson, circuit, data.rtl_source)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    except (IRValidationError, SimulationError, TypeError, ValueError) as exc:
        raise HTTPException(422, str(exc)) from exc
    return {"lesson_id": result.lesson_id, "passed": result.passed, "equivalent": result.equivalent, "rows": result.rows, "rtl_rows": result.rtl_rows}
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
def login(data: AuthIn, response: Response):
    try:
        token = do_login(data.email, data.password)
    except ValueError as exc:
        raise HTTPException(429, str(exc)) from exc
    if not token: raise HTTPException(401, "Invalid credentials")
    response.set_cookie("zturn_session", token, httponly=True, samesite="lax", max_age=3600)
    return {"access_token":token,"token_type":"bearer"}
@app.post("/logout")
def logout(response: Response, authorization: str | None = Header(default=None), session: str | None = Cookie(default=None, alias="zturn_session")):
    if authorization and authorization.lower().startswith("bearer "):
        do_logout(authorization.split(" ", 1)[1].strip())
    do_logout(session)
    response.delete_cookie("zturn_session")
    return {"status": "logged out"}
@app.post("/workspace")
def workspace(data: WorkspaceIn, authorization: str | None = Header(default=None), session: str | None = Cookie(default=None, alias="zturn_session")):
    user_id = require_user(authorization, session)
    with connect() as c:
        cur = c.execute("INSERT INTO workspaces(user_id,name) VALUES(?,?)", (user_id, data.name))
        return {"id":cur.lastrowid,"name":data.name}
@app.get("/api/v1/workspaces")
def workspace_list(authorization: str | None = Header(default=None), session: str | None = Cookie(default=None, alias="zturn_session")):
    user_id = require_user(authorization, session)
    with connect() as c:
        rows = c.execute("SELECT id,user_id,name,created_at FROM workspaces WHERE user_id=? ORDER BY id DESC", (user_id,)).fetchall()
    return [dict(r) for r in rows]
@app.post("/research")
def research(data: ResearchIn, authorization: str | None = Header(default=None), session: str | None = Cookie(default=None, alias="zturn_session")):
    user_id = require_user(authorization, session)
    try: result = run_research(data.question)
    except ValueError as e: raise HTTPException(400, str(e))
    add_knowledge(user_id, data.question, result["result"])
    return result
@app.get("/knowledge")
def knowledge(authorization: str | None = Header(default=None), session: str | None = Cookie(default=None, alias="zturn_session")): return all_nodes(require_user(authorization, session))
@app.post("/circuit/simulate")
def circuit_simulate(circuit: Circuit): return simulate(circuit)
@app.post("/circuit/experiments")
def circuit_experiment(data: ExperimentIn, authorization: str | None = Header(default=None), session: str | None = Cookie(default=None, alias="zturn_session")):
    user_id = require_user(authorization, session)
    result = simulate(data.circuit)
    return {"id":save_experiment(user_id,data.name,data.circuit,result,False),"result":result}
@app.get("/circuit/experiments")
def circuit_experiments(authorization: str | None = Header(default=None), session: str | None = Cookie(default=None, alias="zturn_session")): return list_experiments(require_user(authorization, session))
@app.get("/circuit/experiments/{experiment_id}")
def circuit_experiment_detail(experiment_id: int, authorization: str | None = Header(default=None), session: str | None = Cookie(default=None, alias="zturn_session")):
    experiment = get_experiment(require_user(authorization, session), experiment_id)
    if experiment is None:
        raise HTTPException(404, "experiment not found")
    return experiment
@app.post("/circuit/solder")
def circuit_solder(circuit: Circuit, authorization: str | None = Header(default=None), session: str | None = Cookie(default=None, alias="zturn_session")):
    user_id = require_user(authorization, session)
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
        {"id":"led","title_zh":"点亮 LED","title_en":"Light the LED","target":CHALLENGES["led"]},
        {"id":"not","title_zh":"三值 NOT","title_en":"Ternary NOT","target":CHALLENGES["not"]},
        {"id":"nand","title_zh":"三值 NAND","title_en":"Ternary NAND","target":CHALLENGES["nand"]},
    ]
@app.post("/api/v1/game/verify")
def game_verify(payload: GameVerifyIn):
    challenge_id = payload.challenge_id or payload.challenge.get("id")
    target = CHALLENGES.get(challenge_id)
    if target is None:
        raise HTTPException(400, "valid challenge_id required")
    circuit = payload.circuit
    counts = {}
    for c in circuit.components: counts[c.type] = counts.get(c.type, 0) + 1
    expected_counts = {key: value for key, value in target.items() if key != "min_wires"}
    exact = counts == expected_counts
    wire_ok = len(circuit.wires) >= target["min_wires"]
    sim = simulate(circuit)
    functional = bool(sim["powered"] and sim["leds_on"])
    return {"passed": bool(exact and wire_ok and functional), "component_counts":counts, "simulation":sim}
