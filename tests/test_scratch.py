from zturn.scratch.model import Program, Block
from zturn.scratch.service import run_program

def test_scratch_compile_and_run():
    p=Program(blocks=[Block(id='1',op='TRIT',value=1), Block(id='2',op='TRIT',value=1), Block(id='3',op='ADD'), Block(id='4',op='PRINT')])
    r=run_program(p)
    assert r['status']=='completed'
    assert r['output']==1
    assert 'PUSH_TRIT 1' in r['ternary_code']
