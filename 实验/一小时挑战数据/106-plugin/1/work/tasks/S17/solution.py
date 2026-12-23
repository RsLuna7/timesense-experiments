def solve(data):
    import math
    drive, driven = data
    g = math.gcd(drive, driven)
    return '{}:{}'.format(driven // g, drive // g)
