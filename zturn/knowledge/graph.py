import networkx as nx
from .node import KnowledgeNode

class KnowledgeGraph:
    def __init__(self):
        self.graph = nx.DiGraph()

    def add_node(self, node: KnowledgeNode):
        self.graph.add_node(node.id, **node.__dict__)

    def add_relation(self, source_id: str, target_id: str, relation: str):
        self.graph.add_edge(source_id, target_id, relation=relation)

    def get(self, node_id: str):
        return self.graph.nodes[node_id] if node_id in self.graph else None

    def list_nodes(self):
        return [{"id": n, **data} for n, data in self.graph.nodes(data=True)]

    def count(self) -> int:
        return self.graph.number_of_nodes()
