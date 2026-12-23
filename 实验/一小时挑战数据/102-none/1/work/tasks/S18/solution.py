def solve(data):
    target,specs=data
    if target==0: return 0
    inf=float('inf')
    dp=[inf]*(target+1)
    dp[0]=0
    for t in range(1,target+1):
        for s in specs:
            if s<=t and dp[t-s]+1<dp[t]:
                dp[t]=dp[t-s]+1
    return -1 if dp[target]==inf else dp[target]
