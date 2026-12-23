def solve(data):
    out=[]
    for k in sorted(data):
        for i,op in enumerate(data[k],1):
            out.append([k,i,op])
    return out
