def solve(data):
    target, sizes = data
    inf = float('inf')
    dp = [0] + [inf] * target
    for t in range(1, target + 1):
        for s in sizes:
            if s <= t and dp[t - s] + 1 < dp[t]:
                dp[t] = dp[t - s] + 1
    return -1 if dp[target] == inf else dp[target]
