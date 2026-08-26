from .base import Agent

class EvaluatorAgent(Agent):
    def __init__(self, name: str):
        super().__init__(name, "evaluator")

    def run(self, context: dict) -> dict:
        result = context["experiment_result"]
        best = max(result["results"], key=lambda x: x["score"])
        baseline = result["results"][0]
        improvement = 0.0 if baseline["score"] == 0 else (best["score"] - baseline["score"]) / baseline["score"]
        return {
            "agent": self.name,
            "best": best,
            "baseline": baseline,
            "improvement": round(improvement, 4),
            "validated": best["score"] >= baseline["score"],
        }
