from zturn.core.storage import connect

def add(title, content):
    with connect() as c:
        c.execute("INSERT INTO knowledge(title,content) VALUES(?,?)", (title, content))

def all_nodes():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM knowledge ORDER BY id DESC")]
