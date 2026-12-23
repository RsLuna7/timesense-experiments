def solve(data):
    n,s=data
    d=[0]
    for i in range(1,n+1): d.append(1+min((d[i-v] for v in s if i>=v),default=n+1))
    return d[n] if d[n]<=n else -1
