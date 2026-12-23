def solve(data):
    total = 0
    for a, b in zip(data, data[1:]):
        total += (b - a) % 256
    return total