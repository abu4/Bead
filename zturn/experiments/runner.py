from dataclasses import dataclass
from typing import Any

@dataclass
class ExperimentDefinition:
    name: str
    candidates: list[dict[str, Any]]

class ExperimentRunner:
    def run(self, experiment: ExperimentDefinition, task_id: str) -> dict:
        # Deterministic built-in benchmark. No arbitrary code execution in v0.1.
        results = []
        for candidate in experiment.candidates:
            base = 100.0
            score = round(base * float(candidate["multiplier"]), 4)
            results.append({
                "candidate": candidate["name"],
                "score": score,
            })
        return {"task_id": task_id, "experiment": experiment.name, "results": results}
