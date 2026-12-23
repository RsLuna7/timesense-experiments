def solve(data):
    need, stock = data
    out = {}
    for k, v in need.items():
        gap = v - stock.get(k, 0)
        if gap > 0:
            out[k] = gap
    return out