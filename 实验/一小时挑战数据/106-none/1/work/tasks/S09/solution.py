def solve(data):
    out = {}
    lines = data.splitlines()
    for line in lines[1:]:
        if not line.strip():
            continue
        part, qty = line.split(',')
        part = part.strip().upper()
        out[part] = out.get(part, 0) + int(qty)
    return out