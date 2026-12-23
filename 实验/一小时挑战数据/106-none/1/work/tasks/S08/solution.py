def solve(data):
    x = sorted(data)
    i = len(x) // 2
    return x[i] if len(x) % 2 else (x[i - 1] + x[i]) / 2