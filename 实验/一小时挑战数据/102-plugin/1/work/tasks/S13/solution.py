def solve(data):
    demand, stock = data
    out={}
    for k, v in demand.items():
        gap = v - stock.get(k, 0)
        if gap > 0:
            out[k] = gap
    return out
