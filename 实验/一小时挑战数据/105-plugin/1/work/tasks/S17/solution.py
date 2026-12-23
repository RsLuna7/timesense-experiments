def solve(data):
    from math import gcd
    drive, driven = data
    g = gcd(drive, driven)
    return f"{driven // g}:{drive // g}"
