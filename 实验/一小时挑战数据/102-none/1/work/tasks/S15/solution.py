def solve(data):
    import math
    r,n=data
    def norm(v):
        v=round(v,4)
        return 0.0 if v==0 else v
    return [[norm(r*math.cos(2*math.pi*i/n)),norm(r*math.sin(2*math.pi*i/n))] for i in range(n)]
