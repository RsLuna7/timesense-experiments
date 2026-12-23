def solve(data):
    out = {}
    for k, v in data:
        out[k] = out.get(k, 0) + v
    return out
