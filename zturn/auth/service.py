import hashlib
import re
import secrets
import time
from zturn.core.storage import connect

_tokens = {}
_failed_logins = {}
TOKEN_TTL_SECONDS = 3600
LOGIN_WINDOW_SECONDS = 60
MAX_LOGIN_FAILURES = 5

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
    if len(password) < 8 or len(password) > 1024:
        raise ValueError("password must be between 8 and 1024 characters")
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
    now = time.time()
    failures = [timestamp for timestamp in _failed_logins.get(email, []) if now - timestamp < LOGIN_WINDOW_SECONDS]
    if len(failures) >= MAX_LOGIN_FAILURES:
        raise ValueError("too many login attempts")
    with connect() as c:
        row = c.execute("SELECT id,password_hash FROM users WHERE email=?", (email,)).fetchone()
    if not row or not _verify(password, row["password_hash"]):
        failures.append(now)
        _failed_logins[email] = failures
        return None
    _failed_logins.pop(email, None)
    token = secrets.token_urlsafe(32)
    _tokens[token] = (int(row["id"]), time.time() + TOKEN_TTL_SECONDS)
    return token

def user_from_token(token: str | None):
    if not token:
        return None
    session = _tokens.get(token)
    if not session:
        return None
    user_id, expires_at = session
    if expires_at <= time.time():
        _tokens.pop(token, None)
        return None
    return user_id


def logout(token: str | None):
    if token:
        _tokens.pop(token, None)
