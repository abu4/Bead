# Architecture

v0.1 deliberately stays small:

1. API/CLI accepts a research question.
2. ResearchLoop calls planner, researcher and evaluator.
3. ExperimentRunner runs deterministic built-in experiments only.
4. KnowledgeMemory persists validated discoveries to SQLite.
5. KnowledgeGraph keeps an in-memory NetworkX representation.

This is the engineering baseline for future distributed research features.
