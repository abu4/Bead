from zturn.core.models import ResearchResult
from zturn.experiments.runner import ExperimentDefinition
from zturn.knowledge.node import KnowledgeNode

class ResearchLoop:
    def __init__(self, planner, researcher, evaluator, experiment_runner, knowledge_memory, knowledge_graph, max_iterations=3):
        self.planner = planner
        self.researcher = researcher
        self.evaluator = evaluator
        self.experiment_runner = experiment_runner
        self.knowledge_memory = knowledge_memory
        self.knowledge_graph = knowledge_graph
        self.max_iterations = max_iterations

    def run(self, task):
        task.status = "running"
        plan = self.planner.run({"question": task.question})
        task.plan = plan["plan"]
        research = self.researcher.run({"question": task.question, "plan": task.plan})
        evidence = []
        final_eval = None
        for i in range(self.max_iterations):
            task.iterations = i + 1
            experiment = ExperimentDefinition("builtin_optimization", research["candidates"])
            raw = self.experiment_runner.run(experiment, task.id)
            evaluation = self.evaluator.run({"experiment_result": raw})
            evidence.append({"iteration": i + 1, "experiment": raw, "evaluation": evaluation})
            final_eval = evaluation
            break

        best = final_eval["best"]
        content = (
            f"For question '{task.question}', candidate '{best['candidate']}' "
            f"scored {best['score']} versus baseline {final_eval['baseline']['score']}. "
            f"Estimated improvement: {final_eval['improvement'] * 100:.2f}%."
        )
        node = KnowledgeNode(
            title=f"Discovery for {task.question}",
            content=content,
            confidence=0.95 if final_eval["validated"] else 0.5,
        )
        self.knowledge_memory.save(node, metadata={"task_id": task.id, "evidence": evidence})
        self.knowledge_graph.add_node(node)
        task.status = "completed"
        return ResearchResult(
            task_id=task.id,
            status=task.status,
            answer=content,
            score=best["score"],
            evidence=evidence,
            knowledge_ids=[node.id],
        )
