class ExperimentSandbox:
    """v0.1 policy object: only registered deterministic experiments may run."""
    ALLOWED = {"builtin_optimization"}

    def validate(self, experiment_name: str) -> None:
        if experiment_name not in self.ALLOWED:
            raise ValueError(f"experiment not allowed: {experiment_name}")
