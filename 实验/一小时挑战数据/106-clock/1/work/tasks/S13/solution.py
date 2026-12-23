def solve(data):
    need, stock = data
    out = {}
    for part, want in need.items():
        gap = want - stock.get(part, 0)
        if gap > 0:
            out[part] = gap
    return out
