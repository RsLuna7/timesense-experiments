def solve(data):
    best={}
    for line in data.splitlines():
        parts=line.split(',')
        if len(parts)!=3: continue
        rid, t, v = parts
        try: n=int(t)
        except ValueError: continue
        if rid not in best or n>=best[rid][0]: best[rid]=(n, v)
    return {k: v for k,(_,v) in best.items()}
