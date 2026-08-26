from .base import Agent

class PlannerAgent(Agent):
    def __init__(self, name: str):
        super().__init__(name, "planner")

    def run(self, context: dict) -> dict:
        question = context["question"]
        plan = [
            "clarify objective",
            "generate candidate approaches",
            "run deterministic experiments",
            "evaluate evidence",
            "store validated knowledge",
        ]
        return {"agent": self.name, "question": question, "plan": plan}
