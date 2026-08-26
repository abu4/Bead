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

def _output(component_type, inputs):
    if component_type == "POWER":
        return 1
    if not inputs:
        return None
    if component_type == "T_COMS_NOT":
        return ternary_not(inputs[0])
    if component_type == "T_COMS_NAND":
        return -min(inputs)
    if component_type == "T_COMS_NOR":
        return -max(inputs)
    if component_type == "T_COMS_ADD":
        return max(-1, min(1, sum(inputs)))
    return inputs[0]

def simulate(circuit: Circuit):
    graph = _next_adj(circuit)
    reachable = _reachable(graph, [c.id for c in circuit.components if c.type == "POWER"])
    signals = {c.id: 1 for c in circuit.components if c.type == "POWER"}
    for _ in range(len(circuit.components)):
        changed = False
        for component in circuit.components:
            if component.id not in reachable:
                continue
            inputs = [signals[wire.source] for wire in circuit.wires if wire.target == component.id and wire.source in signals]
            output = _output(component.type, inputs)
            if output is not None and signals.get(component.id) != output:
                signals[component.id] = output
                changed = True
        if not changed:
            break
    leds = [c.id for c in circuit.components if c.type == "LED" and signals.get(c.id, 0) != 0]
    switches = {c.id: c for c in circuit.components if c.type == "SWITCH"}
    active_switches = [cid for cid in switches if cid in reachable]
    ternary = [c.type for c in circuit.components if c.type in TERNARY_TYPES]
    return {
        "powered": bool(reachable),
        "leds_on": leds,
        "switches_active": active_switches,
        "ternary_components": ternary,
        "signals": signals,
        "component_count": len(circuit.components),
        "wire_count": len(circuit.wires),
        "reachable_components": sorted(reachable),
        "state": "RUNNING" if reachable else "IDLE",
    }
