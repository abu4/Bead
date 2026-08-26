from dataclasses import dataclass, field
from typing import Any
from zturn.core.models import ResearchTask, ResearchResult

@dataclass
class RuntimeStats:
    tasks_submitted: int = 0
    tasks_completed: int = 0
    agents_registered: int = 0

class ZturnRuntime:
    def __init__(self, research_loop=None):
        self.research_loop = research_loop
        self.agents: dict[str, Any] = {}
        self.stats = RuntimeStats()
        self.running = False

    def start(self):
        self.running = True
        return self

    def stop(self):
        self.running = False

    def register_agent(self, agent):
        self.agents[agent.name] = agent
        self.stats.agents_registered = len(self.agents)

    def submit(self, task: ResearchTask) -> ResearchResult:
        if not self.running:
            self.start()
        self.stats.tasks_submitted += 1
        if self.research_loop is None:
            raise RuntimeError("research loop is not configured")
        result = self.research_loop.run(task)
        self.stats.tasks_completed += int(result.status == "completed")
        return result
