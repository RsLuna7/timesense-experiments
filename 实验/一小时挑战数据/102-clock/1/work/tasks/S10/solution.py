def solve(data):
    out=[]
    for line in data.splitlines()[1:]:
        line=line.strip()
        if not line: continue
        v,u=line.split(',')
        v=float(v)
        if u.strip()=='in': v*=25.4
        out.append(round(v,3))
    return out
