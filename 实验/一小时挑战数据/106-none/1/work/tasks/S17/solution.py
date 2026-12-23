def solve(data):
    import math
    drive, driven = data
    g = math.gcd(drive, driven)
    return f'{driven // g}:{drive // g}'