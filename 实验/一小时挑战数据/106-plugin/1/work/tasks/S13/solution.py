def solve(data):
    need, stock = data
    return {k: v - stock.get(k, 0) for k, v in need.items() if v > stock.get(k, 0)}
