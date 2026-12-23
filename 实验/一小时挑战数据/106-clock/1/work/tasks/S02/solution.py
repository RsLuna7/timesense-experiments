def solve(data):
    lo, hi, x = data
    return sum(lo <= v <= hi for v in x)
