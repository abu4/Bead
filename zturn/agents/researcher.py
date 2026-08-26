from .base import Agent

class ResearchAgent(Agent):
    def __init__(self, name: str):
        super().__init__(name, "researcher")

    def run(self, context: dict) -> dict:
        question = context["question"]
        candidates = [
            {"name": "baseline", "multiplier": 1.0},
            {"name": "greedy", "multiplier": 1.15},
            {"name": "adaptive", "multiplier": 1.30},
        ]
        return {"agent": self.name, "question": question, "candidates": candidates}
