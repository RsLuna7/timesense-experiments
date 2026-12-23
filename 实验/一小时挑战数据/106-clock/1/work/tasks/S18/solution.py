def solve(data):
    target, specs = data
    best = [target + 1] * (target + 1)
    best[0] = 0
    for v in range(target + 1):
        c = best[v]
        if c == target + 1:
            continue
        for s in specs:
            if v + s <= target and best[v + s] > c + 1:
                best[v + s] = c + 1
    return -1 if best[target] == target + 1 else best[target]
