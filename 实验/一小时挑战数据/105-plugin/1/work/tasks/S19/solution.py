def solve(data):
    out = {}
    for line in data.splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == 'ERROR':
            code = parts[1]
            out[code] = out.get(code, 0) + 1
    return out
