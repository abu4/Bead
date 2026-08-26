from zturn.core.storage import connect

def add(user_id: int, title: str, content: str):
    with connect() as c:
        cur = c.execute("INSERT INTO knowledge(user_id,title,content) VALUES(?,?,?)", (user_id, title, content))
        return int(cur.lastrowid)

def all_nodes(user_id: int):
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT id,title,content,created_at FROM knowledge WHERE user_id=? ORDER BY id DESC", (user_id,)).fetchall()]
