def solve(data):
    lots = set()
    for i, line in enumerate(data.splitlines()):
        if i == 0:
            continue
        parts = line.split(',')
        if len(parts) < 2:
            continue
        if parts[1].strip().upper() == 'NG':
            lots.add(parts[0].strip())
    return sorted(lots)
