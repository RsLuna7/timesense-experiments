def solve(data):
    out={}
    for line in data.splitlines():
        line=line.strip()
        if not line: continue
        parts=line.split()
        if parts[0]=='ERROR':
            out[parts[1]]=out.get(parts[1],0)+1
    return out
