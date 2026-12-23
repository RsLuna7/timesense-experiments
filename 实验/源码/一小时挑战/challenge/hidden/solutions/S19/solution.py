def solve(data):
    from collections import Counter
    return dict(Counter(s.split()[1] for s in data.splitlines() if s.startswith("ERROR ")))
