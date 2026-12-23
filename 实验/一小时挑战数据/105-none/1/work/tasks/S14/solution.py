def solve(data):
    return [[order, i + 1, op] for order in sorted(data) for i, op in enumerate(data[order])]
