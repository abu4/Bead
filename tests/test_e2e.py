from zturn.api.deps import get_runtime
from zturn.core.models import ResearchTask

def test_e2e():
    runtime = get_runtime()
    result = runtime.submit(ResearchTask("Improve experiment efficiency"))
    assert result.status == "completed"
    assert result.knowledge_ids
