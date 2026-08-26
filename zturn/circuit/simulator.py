from .model import Circuit

def simulate(c: Circuit):
    state = {}
    types = {x.id: x.type for x in c.components}
    for x in c.components:
        if x.type == "POWER":
            state[x.id] = 2
        elif x.type == "GROUND":
            state[x.id] = 0
        elif x.type == "SWITCH":
            state[x.id] = 2 if (x.state or 0) else 0
        elif x.type == "CLOCK":
            state[x.id] = 1
        elif x.type == "T_COMS_NOT":
            state[x.id] = 2 if (x.state or 0) == 0 else 0
        else:
            state[x.id] = x.state if x.state is not None else 0
    for _ in range(3):
        changed = False
        for w in c.wires:
            if w.source in state and state.get(w.target) != state[w.source]:
                state[w.target] = state[w.source]
                changed = True
        if not changed:
            break
    return {
        "signals": state,
        "led_on": any(types.get(k) == "LED" and v == 2 for k, v in state.items()),
        "status": "completed"
    }
