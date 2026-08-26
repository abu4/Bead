from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from zturn.core.storage import init_db, connect
from zturn.auth.service import register as create_user, login as do_login
from zturn.research.loop import run_research
from zturn.knowledge.graph import add as add_knowledge, all_nodes
from zturn.circuit.model import Circuit
from zturn.circuit.simulator import simulate
from zturn.circuit.service import save_experiment, list_experiments
from zturn.history import HISTORY
from zturn.scratch.model import Program
from zturn.scratch.service import run_program

init_db()
app = FastAPI(title="Zturn v0.1.3-beta", version="0.1.3")

@app.get("/health")
def health():
    return {"status": "ok", "version": "0.1.3"}

class AuthIn(BaseModel):
    email: str
    password: str

class ResearchIn(BaseModel):
    question: str

class WorkspaceIn(BaseModel):
    user_id: int
    name: str

class ExperimentIn(BaseModel):
    name: str = "Ternary Experiment"
    user_id: int | None = None
    circuit: Circuit

@app.get("/", response_class=HTMLResponse)
def home():
    return "<h1>Zturn</h1><p><a href='/register'>Register / 注册</a> · <a href='/login'>Login / 登录</a> · <a href='/circuit'>Ternary Circuit Lab / 三进制实验室</a> · <a href='/history'>Ternary History / 三进制历史</a></p>"

@app.get("/register", response_class=HTMLResponse)
def register_page():
    return """<h2>Register / 注册</h2><form id='f'><input name='email' placeholder='Email' required><input name='password' type='password' placeholder='Password' required><button>Register</button></form><pre id='o'></pre><script>f.onsubmit=async(e)=>{e.preventDefault();const r=await fetch('/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))});o.textContent=await r.text()}</script>"""

@app.post("/register")
def register(data: AuthIn):
    try:
        uid = create_user(data.email, data.password)
    except Exception:
        raise HTTPException(400, "Registration failed or email already exists")
    return {"user_id": uid, "status": "registered"}

@app.get("/login", response_class=HTMLResponse)
def login_page():
    return """<h2>Login / 登录</h2><form id='f'><input name='email' placeholder='Email' required><input name='password' type='password' placeholder='Password' required><button>Login</button></form><pre id='o'></pre><script>f.onsubmit=async(e)=>{e.preventDefault();const r=await fetch('/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))});o.textContent=await r.text()}</script>"""

@app.post("/login")
def login(data: AuthIn):
    token = do_login(data.email, data.password)
    if not token:
        raise HTTPException(401, "Invalid credentials")
    return {"access_token": token, "token_type": "bearer"}

@app.post("/workspace")
def workspace(data: WorkspaceIn):
    with connect() as c:
        cur = c.execute("INSERT INTO workspaces(user_id,name) VALUES(?,?)", (data.user_id, data.name))
        return {"id": cur.lastrowid, "name": data.name}

@app.post("/research")
def research(data: ResearchIn):
    result = run_research(data.question)
    add_knowledge(data.question, result["result"])
    return result

@app.get("/knowledge")
def knowledge():
    return all_nodes()

@app.post("/circuit/simulate")
def circuit_simulate(circuit: Circuit):
    return simulate(circuit)

@app.post("/circuit/experiments")
def circuit_experiment(data: ExperimentIn):
    result = simulate(data.circuit)
    eid = save_experiment(data.user_id, data.name, data.circuit, result)
    return {"id": eid, "result": result}

@app.get("/circuit/experiments/{user_id}")
def circuit_experiments(user_id: int):
    return list_experiments(user_id)


SCRATCH_HTML = r"""<!doctype html><html><head><meta charset="utf-8"><title>Zturn Tri-Scratch</title><style>body{font-family:Arial,sans-serif;margin:20px;max-width:1200px}.toolbar{margin-bottom:10px}.grid{display:grid;grid-template-columns:260px 1fr 360px;gap:12px}.panel{border:1px solid #bbb;border-radius:8px;padding:10px}.block{display:block;width:100%;margin:5px 0;padding:8px;border:1px solid #888;border-radius:6px;background:#f4f4f4;text-align:left;cursor:pointer}.slot{min-height:300px;background:#fafafa}.item{padding:7px;margin:5px;background:#e8eef8;border-radius:5px;cursor:pointer}.zh{display:inline}.en{display:none}body.en .zh{display:none}body.en .en{display:inline}pre{white-space:pre-wrap}.small{font-size:13px;color:#555}</style></head><body><div class="toolbar"><button onclick="setLang('zh')">中文</button><button onclick="setLang('en')">English</button><a href="/circuit">Circuit Lab</a> <a href="/history">History</a></div><h1><span class="zh">三进制 Scratch 编程实验室</span><span class="en">Tri-Scratch Programming Lab</span></h1><p><span class="zh">从 0 开始拖入积木，编译成三进制指令，再运行小型 VM。</span><span class="en">Build from zero, compile blocks into ternary instructions, then run a tiny VM.</span></p><div class="grid"><div class="panel"><b><span class="zh">积木 / Blocks</span><span class="en">Blocks</span></b><button class="block" onclick="add('TRIT',1)">TRIT +1 / 正一</button><button class="block" onclick="add('TRIT',0)">TRIT 0 / 零</button><button class="block" onclick="add('TRIT',-1)">TRIT -1 / 负一</button><button class="block" onclick="add('ADD')">ADD / 加</button><button class="block" onclick="add('SUB')">SUB / 减</button><button class="block" onclick="add('MUL')">MUL / 乘</button><button class="block" onclick="add('NOT')">NOT / 反相</button><button class="block" onclick="add('MAX')">MAX / 最大</button><button class="block" onclick="add('MIN')">MIN / 最小</button><button class="block" onclick="add('PRINT')">PRINT / 输出</button><button class="block" onclick="run()">▶ Run / 运行</button></div><div class="panel"><b><span class="zh">程序</span><span class="en">Program</span></b><div id="program" class="slot"></div><button onclick="clearAll()">Clear / 清空</button></div><div class="panel"><b><span class="zh">编译与 BitNet 路径</span><span class="en">Compile & BitNet Path</span></b><pre id="out">等待运行…</pre><p class="small"><span class="zh">这是教育用途的三进制 BitNet 风格小实验，不是 Microsoft BitNet/bitnet.cpp。</span><span class="en">Educational ternary BitNet-style demo; not Microsoft BitNet/bitnet.cpp.</span></p></div></div><script>let blocks=[];let n=0;function setLang(l){document.body.className=l==='en'?'en':'';localStorage.setItem('zturn_lang',l)}setLang(localStorage.getItem('zturn_lang')||'zh');function add(op,value=null){blocks.push({id:'b'+(++n),op:op,value:value});render()}function render(){document.getElementById('program').innerHTML=blocks.map((b,i)=>`<div class="item" onclick="blocks.splice(${i},1);render()">${i+1}. ${b.op}${b.value!==null&&b.value!==undefined?' '+b.value:''}</div>`).join('')}function clearAll(){blocks=[];render();document.getElementById('out').textContent=''}async function run(){const r=await fetch('/scratch/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:'Tri-Scratch',blocks:blocks})});document.getElementById('out').textContent=JSON.stringify(await r.json(),null,2)}render()</script></body></html>"""

@app.post("/scratch/run")
def scratch_run(program: Program):
    return run_program(program)

@app.get("/scratch", response_class=HTMLResponse)
def scratch_page():
    return SCRATCH_HTML

@app.get("/history", response_class=HTMLResponse)
def history_page():
    rows = "".join(
        f"<section class='item'><div class='year'>{h['year']}</div><h2><span class='zh'>{h['title_zh']}</span><span class='en'>{h['title_en']}</span></h2><p><span class='zh'>{h['body_zh']}</span><span class='en'>{h['body_en']}</span></p></section>"
        for h in HISTORY
    )
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>Ternary Computing History / 三进制历史</title><style>body{{font-family:Arial,sans-serif;margin:24px;max-width:960px}}.toolbar{{position:sticky;top:0;background:#fff;padding:12px 0;border-bottom:1px solid #ddd}}button{{margin-right:8px;padding:8px 12px}}.item{{border-left:4px solid #555;padding:8px 18px;margin:18px 0;background:#fafafa}}.year{{font-weight:bold;font-size:20px}}.en{{display:none}}body.en .zh{{display:none}}body.en .en{{display:inline}}a{{margin-right:14px}}</style></head><body><div class='toolbar'><button onclick="setLang('zh')">中文</button><button onclick="setLang('en')">English</button><a href='/'>Home</a><a href='/circuit'>Ternary Lab</a></div><h1><span class='zh'>3进制历史发展</span><span class='en'>History of Ternary Computing</span></h1><p><span class='zh'>从早期平衡三进制计算，到 Setun，再到现代多值计算研究。</span><span class='en'>From early balanced-ternary machines and Setun to modern multi-valued computing research.</span></p>{rows}<script>function setLang(l){{document.body.className=l==='en'?'en':'';localStorage.setItem('zturn_lang',l)}}setLang(localStorage.getItem('zturn_lang')||'zh')</script></body></html>"""

@app.get("/circuit", response_class=HTMLResponse)
def circuit_page():
    return '''<!doctype html>
<html><head><title>Zturn Ternary Circuit Lab</title>
<style>
body{font-family:Arial,sans-serif;margin:20px}#board{height:520px;border:1px solid #aaa;position:relative;background:#f6f6f6}
button{margin:3px;padding:7px}.en{display:none}body.en .zh{display:none}body.en .en{display:inline}.cmp{position:absolute;cursor:move}
</style></head><body>
<div><button onclick="setLang('zh')">中文</button><button onclick="setLang('en')">English</button><a href="/history">3进制历史 / Ternary History</a></div><h1><span class="zh">Zturn 三进制电路实验室</span><span class="en">Zturn Ternary Circuit Lab</span></h1><p><span class="zh">第一阶段：添加元件并模拟三进制信号（0/1/2）。</span><span class="en">Phase 1: add components and simulate ternary signals (0/1/2).</span></p>
<div id="palette">
<button onclick="add('POWER')">Power / 电源</button><button onclick="add('GROUND')">Ground / 地</button>
<button onclick="add('RESISTOR')">Resistor / 电阻</button><button onclick="add('CAPACITOR')">Capacitor / 电容</button>
<button onclick="add('LED')">LED</button><button onclick="add('SWITCH')">Switch / 开关</button>
<button onclick="add('CLOCK')">Clock / 时钟</button><button onclick="add('T_COMS_NOT')">T-COMS NOT</button>
<button onclick="add('T_COMS_NAND')">T-COMS NAND</button><button onclick="add('T_COMS_NOR')">T-COMS NOR</button>
<button onclick="add('T_COMS_ADD')">T-COMS ADD</button><button onclick="runSim()">Run / 运行</button>
</div><div id="board"></div><pre id="log"></pre>
<script>let n=0,comps=[];
function add(type){const id='c'+(++n),e=document.createElement('button');e.className='cmp';e.textContent=type;e.style.left=(20+n*70)%720+'px';e.style.top=(40+n*37)%430+'px';e.dataset.id=id;document.getElementById('board').appendChild(e);comps.push({id,type,x:0,y:0});}
async function runSim(){const r=await fetch('/circuit/simulate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({components:comps,wires:[]})});document.getElementById('log').textContent=JSON.stringify(await r.json(),null,2);}
function setLang(l){document.body.className=l==='en'?'en':'';localStorage.setItem('zturn_lang',l)}setLang(localStorage.getItem('zturn_lang')||'zh')</script></body></html>'''
