# Educational BitNet-style toy runner. It is NOT Microsoft's bitnet.cpp.
# Microsoft BitNet b1.58 uses ternary weights {-1,0,1}; this demo uses the same
# ternary value space for a tiny, deterministic local VM rather than an LLM.

def ternary_dot(weights, activations):
    return sum(w*a for w,a in zip(weights,activations))

def run_toy_bitnet(inputs):
    weights=[1,0,-1,1]
    score=ternary_dot(weights, inputs[:4])
    return 1 if score>0 else (-1 if score<0 else 0)

def note():
    return 'Educational ternary VM; not an implementation of Microsoft BitNet/bitnet.cpp.'
