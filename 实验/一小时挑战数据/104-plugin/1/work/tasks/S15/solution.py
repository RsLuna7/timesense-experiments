def solve(data):
    import math
    r,n=data
    out=[]
    for k in range(n):
        a=2*math.pi*k/n
        x=round(r*math.cos(a),4)
        y=round(r*math.sin(a),4)
        if x==0: x=0.0
        if y==0: y=0.0
        out.append([x,y])
    return out
