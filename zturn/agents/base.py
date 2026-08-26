from abc import ABC, abstractmethod

class Agent(ABC):
    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self.memory: list[dict] = []

    @abstractmethod
    def run(self, context: dict) -> dict:
        raise NotImplementedError
