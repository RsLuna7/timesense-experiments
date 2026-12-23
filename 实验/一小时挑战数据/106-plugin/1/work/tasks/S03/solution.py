def solve(data):
    return sum((b - a) % 256 for a, b in zip(data, data[1:]))
