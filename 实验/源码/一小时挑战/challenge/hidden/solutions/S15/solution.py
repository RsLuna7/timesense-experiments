def solve(data):
    import math
    return [[round(f(2*math.pi*i/data[1])*data[0],4) or 0.0 for f in (math.cos,math.sin)] for i in range(data[1])]
