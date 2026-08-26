import base64
import hashlib
import hmac
from zturn.core.storage import connect

SECRET = b"zturn-dev-secret-change-me"

def _hash(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register(email,password):
    with connect() as c:
        cur=c.execute("INSERT INTO users(email,password_hash) VALUES(?,?)",(email,_hash(password)))
        return cur.lastrowid

def login(email,password):
    with connect() as c: row=c.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
    if not row or not hmac.compare_digest(row["password_hash"],_hash(password)): return None
    raw=f"{row['id']}:{email}".encode(); sig=hmac.new(SECRET,raw,hashlib.sha256).hexdigest()
    return base64.urlsafe_b64encode(raw).decode()+"."+sig
