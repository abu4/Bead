import hashlib
import re
import secrets
from zturn.core.storage import connect

_tokens = {}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def _hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 160000)
    return salt.hex() + "$" + digest.hex()

def _verify(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 160000)
        return secrets.compare_digest(digest.hex(), digest_hex)
    except Exception:
        return False

def register(email: str, password: str) -> int:
    email = email.strip().lower()
    if not EMAIL_RE.match(email):
        raise ValueError("valid email required")
    if len(password) < 8:
        raise ValueError("password must be at least 8 characters")
    with connect() as c:
        try:
            cur = c.execute("INSERT INTO users(email,password_hash) VALUES(?,?)", (email, _hash(password)))
        except Exception as exc:
            if "UNIQUE" in str(exc).upper():
                raise ValueError("email already registered") from exc
            raise
        return int(cur.lastrowid)

def login(email: str, password: str):
    email = email.strip().lower()
    with connect() as c:
        row = c.execute("SELECT id,password_hash FROM users WHERE email=?", (email,)).fetchone()
    if not row or not _verify(password, row["password_hash"]):
        return None
    token = secrets.token_urlsafe(32)
    _tokens[token] = int(row["id"])
    return token

def user_from_token(token: str | None):
    return _tokens.get(token) if token else None
