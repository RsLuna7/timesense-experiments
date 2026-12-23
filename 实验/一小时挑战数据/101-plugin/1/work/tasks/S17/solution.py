from math import gcd
def solve(data):
    d,f=data
    g=gcd(d,f)
    return str(f//g)+':'+str(d//g)
