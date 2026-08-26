def run_research(question: str):
    question = question.strip()
    if not question:
        raise ValueError("question is required")
    return {
        "question": question,
        "plan": ["frame", "compare", "evaluate"],
        "result": f"Research workflow scaffold prepared for: {question}",
        "confidence": 0.0,
        "status": "scaffold",
    }
