from zturn.experiments.runner import ExperimentRunner, ExperimentDefinition

def test_builtin_experiment():
    exp = ExperimentDefinition("builtin_optimization", [{"name":"a","multiplier":1.0},{"name":"b","multiplier":1.2}])
    result = ExperimentRunner().run(exp, "R-test")
    assert result["results"][1]["score"] > result["results"][0]["score"]
