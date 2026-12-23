import math
def solve(data):
    r,n=data
    pts=[]
    for k in range(n):
        t=2*math.pi*k/n
        x=round(r*math.cos(t),4)+0.0
        y=round(r*math.sin(t),4)+0.0
        pts.append([x,y])
    return pts

