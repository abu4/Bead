import tempfile
from zturn.api.deps import get_settings, get_runtime

def pytest_configure(config):
    td = tempfile.mkdtemp(prefix="zturn-test-")
    settings = get_settings()
    object.__setattr__(settings, "db_path", td + "/zturn.db")
