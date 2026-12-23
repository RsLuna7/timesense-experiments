def solve(data):
    best = cur = 0
    for line in data.splitlines():
        line = line.strip()
        if not line:
            continue
        if int(line) > 80:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best
