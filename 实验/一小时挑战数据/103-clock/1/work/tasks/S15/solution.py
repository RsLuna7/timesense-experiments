def solve(data):
    import math
    r, n = data
    out=[]
    for i in range(n):
        ang = 2*math.pi*i/n
        x = round(r*math.cos(ang), 4)
        y = round(r*math.sin(ang), 4)
        out.append([0.0 if x==0 else x, 0.0 if y==0 else y])
    return out
