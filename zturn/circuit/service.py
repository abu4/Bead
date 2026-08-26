import json
from zturn.core.storage import connect
from .model import Circuit

def save_experiment(user_id: int, name: str, circuit: Circuit, result, soldered: bool = False):
    with connect() as c:
        cur = c.execute(
            "INSERT INTO experiments(user_id,name,circuit_json,result_json,soldered) VALUES(?,?,?,?,?)",
            (user_id, name, circuit.model_dump_json(), json.dumps(result), 1 if soldered else 0),
        )
        return int(cur.lastrowid)

def list_experiments(user_id: int):
    with connect() as c:
        rows = c.execute(
            "SELECT id,name,circuit_json,result_json,soldered,created_at FROM experiments WHERE user_id=? ORDER BY id DESC",
            (user_id,),
        ).fetchall()
    experiments = []
    for row in rows:
        item = dict(row)
        item["circuit"] = json.loads(item.pop("circuit_json"))
        item["result"] = json.loads(item.pop("result_json"))
        experiments.append(item)
    return experiments


def get_experiment(user_id: int, experiment_id: int):
    with connect() as c:
        row = c.execute(
            "SELECT id,name,circuit_json,result_json,soldered,created_at FROM experiments WHERE id=? AND user_id=?",
            (experiment_id, user_id),
        ).fetchone()
    if row is None:
        return None
    item = dict(row)
    item["circuit"] = json.loads(item.pop("circuit_json"))
    item["result"] = json.loads(item.pop("result_json"))
    return item
