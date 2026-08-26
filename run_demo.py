from zturn.api.deps import get_runtime
from zturn.core.models import ResearchTask

runtime = get_runtime()
result = runtime.submit(ResearchTask("Find a better optimization strategy"))
print("=== Zturn Research Demo ===")
print(result.answer)
print("Knowledge node:", result.knowledge_ids[0])
