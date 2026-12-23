def solve(data):
    x=sorted(data)
    n = len(x)
    if n % 2:
        return x[n // 2]
    return (x[n // 2 - 1] + x[n // 2]) / 2
