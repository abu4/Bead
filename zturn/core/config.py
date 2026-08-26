from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    db_path: str = os.getenv("ZTURN_DB_PATH", "./data/zturn.db")
    log_level: str = os.getenv("ZTURN_LOG_LEVEL", "INFO")
    host: str = os.getenv("ZTURN_HOST", "127.0.0.1")
    port: int = int(os.getenv("ZTURN_PORT", "8000"))
