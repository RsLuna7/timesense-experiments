import math
def solve(data):
    r,n=data
    out=[]
    for i in range(n):
        ang=2*math.pi*i/n
        x=round(r*math.cos(ang),4)
        y=round(r*math.sin(ang),4)
        if x==0: x=0.0
        if y==0: y=0.0
        out.append([x,y])
    return out
