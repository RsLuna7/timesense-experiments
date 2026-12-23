def solve(data):
    best={}
    for line in data.splitlines():
        line=line.strip()
        if not line: continue
        parts=line.split(',')
        if len(parts)<3: continue
        ident,stamp,reading=parts[0],parts[1],parts[2]
        try: n=int(stamp)
        except ValueError: continue
        if ident not in best or n>=best[ident][0]: best[ident]=(n,reading)
    return {k:v[1] for k,v in best.items()}
