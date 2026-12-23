def solve(data):
    lo, hi, xs = data
    return sum(lo <= v <= hi for v in xs)