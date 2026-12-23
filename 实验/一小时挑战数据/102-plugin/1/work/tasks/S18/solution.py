def solve(data):
    target, specs = data
    dp = [0] + [None]*target
    for t in range(1, target+1):
        for s in specs:
            if s <= t and dp[t-s] is not None:
                if dp[t] is None or dp[t-s]+1 < dp[t]:
                    dp[t] = dp[t-s]+1
    return dp[target] if dp[target] is not None else -1
