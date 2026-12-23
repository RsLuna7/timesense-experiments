def solve(data):
    import math
    a,b=data
    g=math.gcd(a,b)
    return '{}:{}'.format(b//g,a//g)
