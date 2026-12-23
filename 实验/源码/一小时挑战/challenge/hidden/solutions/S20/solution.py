def solve(data):
    best=n=0
    for v in data.split():
        n=n+1 if int(v)>80 else 0
        best=max(best,n)
    return best
