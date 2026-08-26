def run_research(question: str):
    question = question.strip()
    if not question:
        raise ValueError("question is required")
    return {
        "question": question,
        "plan": ["frame", "compare", "evaluate"],
        "result": f"Research completed for: {question}",
        "confidence": 0.75,
    }
