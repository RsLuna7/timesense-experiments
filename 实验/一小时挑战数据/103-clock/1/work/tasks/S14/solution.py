def solve(data):
    out=[]
    for order in sorted(data):
        for i, op in enumerate(data[order], 1):
            out.append([order, i, op])
    return out
