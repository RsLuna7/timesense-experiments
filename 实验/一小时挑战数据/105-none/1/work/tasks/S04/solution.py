def solve(data):
    out = {}
    for tool, secs in data:
        out[tool] = out.get(tool, 0) + secs
    return out
