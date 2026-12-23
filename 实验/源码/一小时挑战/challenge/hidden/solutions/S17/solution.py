def solve(data):
    import math
    a,b=data
    g=math.gcd(a,b)
    return f"{b//g}:{a//g}"
