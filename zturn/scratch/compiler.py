def compile_program(blocks):
    instructions = []
    supported = {"ADD","SUB","MUL","NOT","MAX","MIN","PRINT","SOLDER","WIRE","BOARD_RUN"}
    for b in blocks:
        op = b.op.upper()
        if op == "TRIT":
            if b.value is None:
                raise ValueError("TRIT requires a value")
            value = b.value
            if value not in (-1,0,1):
                raise ValueError("TRIT must be -1, 0 or 1")
            instructions.append({"op": "PUSH", "arg": value})
        elif op in supported:
            instructions.append({"op": op})
        else:
            raise ValueError(f"Unsupported block: {op}")
    return instructions
