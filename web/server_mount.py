from pathlib import Path
from fastapi.staticfiles import StaticFiles

def mount_web(app):
    web_dir = Path(__file__).resolve().parent
    app.mount("/playground", StaticFiles(directory=web_dir, html=True), name="playground")
