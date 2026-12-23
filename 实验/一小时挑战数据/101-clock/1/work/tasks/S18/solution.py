def solve(data):
    target,coins=data
    if target<0: return -1
    dp=[0]+[float('inf')]*target
    for v in range(1,target+1):
        for c in coins:
            if c<=v and dp[v-c]+1<dp[v]:
                dp[v]=dp[v-c]+1
    return dp[target] if dp[target]!=float('inf') else -1

