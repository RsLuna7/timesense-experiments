def solve(data):
    out={}
    for line in data.splitlines():
        parts=line.split()
        if len(parts)>=2 and parts[0]=='ERROR':
            out[parts[1]]=out.get(parts[1],0)+1
    return out
