TRIT_VALUES = (-1, 0, 1)

OPS = {
    'TRIT': 'PUSH_TRIT',
    'ADD': 'ADD',
    'SUB': 'SUB',
    'MUL': 'MUL',
    'NOT': 'NOT',
    'MAX': 'MAX',
    'MIN': 'MIN',
    'STORE': 'STORE',
    'LOAD': 'LOAD',
    'PRINT': 'PRINT',
}

def compile_program(program):
    code=[]
    for b in program.blocks:
        op=b.op.upper()
        if op not in OPS:
            raise ValueError(f'Unsupported block: {op}')
        if op == 'TRIT':
            v=int(b.value)
            if v not in TRIT_VALUES:
                raise ValueError('TRIT must be -1, 0, or 1')
            code.append(f'PUSH_TRIT {v}')
        elif op in {'STORE','LOAD'}:
            code.append(f'{OPS[op]} {b.value or "x"}')
        else:
            code.append(OPS[op])
    return code
