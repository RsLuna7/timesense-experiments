def solve(data):
    out={}
    for line in data.splitlines():
        parts=line.split()
        if not parts: continue
        if parts[0]=='ERROR' and len(parts)>1:
            out[parts[1]]=out.get(parts[1],0)+1
    return out
