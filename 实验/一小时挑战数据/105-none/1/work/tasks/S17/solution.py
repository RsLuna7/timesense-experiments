def solve(data):
    from math import gcd
    driver, driven = data
    g = gcd(driver, driven)
    return '{0}:{1}'.format(driven // g, driver // g)
