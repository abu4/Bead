import json
from zturn.core.storage import connect

def save_experiment(user_id, name, circuit, result):
    with connect() as c:
        cur = c.execute(
            "INSERT INTO experiments(user_id,name,circuit_json,result_json) VALUES(?,?,?,?)",
            (user_id, name, circuit.model_dump_json(), json.dumps(result))
        )
        return cur.lastrowid

def list_experiments(user_id):
    with connect() as c:
        return [dict(r) for r in c.execute(
            "SELECT id,name,result_json FROM experiments WHERE user_id=? ORDER BY id DESC", (user_id,)
        )]
