from math import gcd
def solve(data):
    a,b=data
    g=gcd(a,b)
    return f'{b//g}:{a//g}'

