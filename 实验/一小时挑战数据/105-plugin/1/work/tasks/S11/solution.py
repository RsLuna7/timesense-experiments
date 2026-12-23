def solve(data):
    import csv, io
    best = {}
    for row in csv.DictReader(io.StringIO(data)):
        dev, seq = row['id'].strip(), int(row['t'])
        if dev not in best or seq >= best[dev][0]:
            best[dev] = (seq, row['v'])
    return {dev: val for dev, (seq, val) in best.items()}
