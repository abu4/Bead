from zturn.core.storage import connect

def add(title: str, content: str):
    with connect() as c:
        cur = c.execute("INSERT INTO knowledge(title,content) VALUES(?,?)", (title, content))
        return int(cur.lastrowid)

def all_nodes():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT id,title,content,created_at FROM knowledge ORDER BY id DESC").fetchall()]
