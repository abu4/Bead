from .compiler import compile_program
from .vm import TritVM
from .bitnet_demo import run_toy_bitnet, note

def run_program(program):
    code=compile_program(program)
    vm=TritVM()
    output=vm.run(code)
    bitnet=run_toy_bitnet([output, 0, 1, -1])
    return {
        'status':'completed',
        'output':output,
        'ternary_code':code,
        'vm_trace':vm.trace,
        'bitnet_demo_output':bitnet,
        'bitnet_note':note(),
    }
