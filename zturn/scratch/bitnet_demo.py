"""Educational ternary dot-product demo. Not Microsoft's BitNet/bitnet.cpp."""
def ternary_dot(weights, inputs):
    if len(weights) != len(inputs):
        raise ValueError("weights and inputs must have equal length")
    return sum(max(-1, min(1, int(w))) * max(-1, min(1, int(x))) for w, x in zip(weights, inputs))

def demo():
    weights = [1, 0, -1, 1]
    inputs = [1, 1, -1, 0]
    return {"weights": weights, "inputs": inputs, "dot": ternary_dot(weights, inputs), "label": "educational ternary dot product", "not_bitnet_cpp": True}
