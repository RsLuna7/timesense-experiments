import math
def solve(data):
    r,n=data
    out=[]
    for i in range(n):
        a=2*math.pi*i/n
        x=round(r*math.cos(a),4)+0.0
        y=round(r*math.sin(a),4)+0.0
        out.append([x,y])
    return out
