def solve(data):
    x = sorted(data)
    n = len(x)
    i = n // 2
    return x[i] if n % 2 else (x[i - 1] + x[i]) / 2
