from math import gcd


def solve(data):
    driver, driven = data
    g = gcd(driver, driven)
    return f'{driven // g}:{driver // g}'
