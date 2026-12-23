def solve(data):
    return sum((b-a) for a,b in zip(data,data[1:]))
