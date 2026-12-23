from math import gcd


def solve(data):
    driver,driven=data
    g=gcd(driver,driven)
    return str(driven//g)+':'+str(driver//g)
