def solve(data):
    import csv, io
    best = {}
    for row in csv.DictReader(io.StringIO(data)):
        dev = row['id']
        t = int(row['t'])
        if dev not in best or t >= best[dev][0]:
            best[dev] = (t, row['v'])
    return {dev: v[1] for dev, v in best.items()}
