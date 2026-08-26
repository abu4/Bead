from functools import lru_cache
from zturn.core.config import Settings
from zturn.core.runtime import ZturnRuntime
from zturn.knowledge.graph import KnowledgeGraph
from zturn.knowledge.memory import KnowledgeMemory
from zturn.experiments.runner import ExperimentRunner
from zturn.agents import PlannerAgent, ResearchAgent, EvaluatorAgent
from zturn.research.loop import ResearchLoop

@lru_cache
def get_settings() -> Settings:
    return Settings()

@lru_cache
def get_runtime() -> ZturnRuntime:
    settings = get_settings()
    memory = KnowledgeMemory(settings.db_path)
    graph = KnowledgeGraph()
    planner = PlannerAgent("planner-001")
    researcher = ResearchAgent("researcher-001")
    evaluator = EvaluatorAgent("evaluator-001")
    loop = ResearchLoop(planner, researcher, evaluator, ExperimentRunner(), memory, graph)
    runtime = ZturnRuntime(loop)
    runtime.register_agent(planner)
    runtime.register_agent(researcher)
    runtime.register_agent(evaluator)
    return runtime.start()
