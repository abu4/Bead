def _clip(x): return max(-1, min(1, x))

def run_vm(instructions, max_instructions=1000):
    if len(instructions) > max_instructions:
        raise ValueError("program exceeds instruction limit")
    stack=[]; output=[]; events=[]
    for ins in instructions:
        op=ins["op"]
        if op == "PUSH":
            stack.append(_clip(int(ins["arg"])))
        elif op in {"ADD","SUB","MUL","MAX","MIN"}:
            if len(stack)<2: raise ValueError(f"{op} needs 2 values")
            b,a=stack.pop(),stack.pop()
            if op=="ADD": stack.append(_clip(a+b))
            elif op=="SUB": stack.append(_clip(a-b))
            elif op=="MUL": stack.append(_clip(a*b))
            elif op=="MAX": stack.append(max(a,b))
            elif op=="MIN": stack.append(min(a,b))
        elif op == "NOT":
            if not stack: raise ValueError("NOT needs 1 value")
            stack.append(-stack.pop())
        elif op == "PRINT":
            if not stack: raise ValueError("PRINT needs 1 value")
            output.append(stack[-1])
        elif op == "SOLDER":
            events.append("solder")
        elif op == "WIRE":
            events.append("wire")
        elif op == "BOARD_RUN":
            events.append("board_run")
        else:
            raise ValueError(f"Unsupported opcode: {op}")
    return {"stack": stack, "output": output, "events": events}
