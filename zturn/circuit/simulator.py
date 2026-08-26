from collections import defaultdict, deque
from .model import Circuit

TERNARY_TYPES = {"T_COMS_NOT", "T_COMS_NAND", "T_COMS_NOR", "T_COMS_ADD"}

def _next_adj(circuit):
    graph = defaultdict(list)
    for w in circuit.wires:
        graph[w.source].append(w.target)
    return graph

def _reachable(graph, starts):
    seen = set(starts)
    q = deque(starts)
    while q:
        cur = q.popleft()
        for nxt in graph.get(cur, []):
            if nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return seen

def ternary_not(a):
    return -a if a in (-1,0,1) else 0

def simulate(circuit: Circuit):
    by_id = {c.id: c for c in circuit.components}
    graph = _next_adj(circuit)
    reachable = _reachable(graph, [c.id for c in circuit.components if c.type == "POWER"])
    leds = [c.id for c in circuit.components if c.type == "LED" and c.id in reachable]
    switches = {c.id: c for c in circuit.components if c.type == "SWITCH"}
    active_switches = [cid for cid in switches if cid in reachable]
    ternary = [c.type for c in circuit.components if c.type in TERNARY_TYPES]
    return {
        "powered": bool(reachable),
        "leds_on": leds,
        "switches_active": active_switches,
        "ternary_components": ternary,
        "component_count": len(circuit.components),
        "wire_count": len(circuit.wires),
        "reachable_components": sorted(reachable),
        "state": "RUNNING" if reachable else "IDLE",
    }
