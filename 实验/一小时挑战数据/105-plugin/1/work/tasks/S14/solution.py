def solve(data):
    out = []
    for key in sorted(data):
        for i, step in enumerate(data[key], 1):
            out.append([key, i, step])
    return out
