import math

def solve(data):
    radius, n = data
    pts=[]
    for i in range(n):
        a = 2*math.pi*i/n
        x = round(radius*math.cos(a), 4)
        y = round(radius*math.sin(a), 4)
        if x == 0:
            x = 0.0
        if y == 0:
            y = 0.0
        pts.append([x, y])
    return pts
