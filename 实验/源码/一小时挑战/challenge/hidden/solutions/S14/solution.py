def solve(data):
    return [[k,i,v] for k in sorted(data) for i,v in enumerate(data[k],1)]
