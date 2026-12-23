def solve(data):
    target,coins=data
    INF=float('inf')
    dp=[INF]*(target+1)
    dp[0]=0
    for t in range(1,target+1):
        for c in coins:
            if c<=t and dp[t-c]+1<dp[t]:
                dp[t]=dp[t-c]+1
    return dp[target] if dp[target]<INF else -1
