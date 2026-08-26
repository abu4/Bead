from .compiler import compile_program
from .vm import run_vm

def run_program(program):
    instructions = compile_program(program.blocks)
    result = run_vm(instructions)
    return {
        "name": program.name,
        "instructions": instructions,
        "result": result,
        "bitnet_style": "educational ternary VM; not Microsoft BitNet/bitnet.cpp",
    }

def solder_to_blocks(circuit):
    blocks = [{"op": "SOLDER"}]
    component_map = {c.id: c.type for c in circuit.components}
    for ctype in ("POWER","GROUND","RESISTOR","CAPACITOR","LED","SWITCH","CLOCK","T_COMS_NOT","T_COMS_NAND","T_COMS_NOR","T_COMS_ADD"):
        count = sum(1 for v in component_map.values() if v == ctype)
        for _ in range(count):
            blocks.append({"op": "WIRE" if ctype in {"POWER","GROUND"} else "SOLDER"})
    for _ in circuit.wires:
        blocks.append({"op": "WIRE"})
    blocks.append({"op": "BOARD_RUN"})
    return blocks
