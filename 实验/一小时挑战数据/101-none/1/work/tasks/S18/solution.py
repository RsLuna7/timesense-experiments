def solve(data):
    target,coins=data
    if target==0:
        return 0
    inf=float('inf')
    dp=[0]+[inf]*target
    for c in coins:
        if c<=0: continue
        for t in range(c,target+1):
            if dp[t-c]+1<dp[t]:
                dp[t]=dp[t-c]+1
    return dp[target] if dp[target]<inf else -1
