def solve(data):
    import csv
    import io
    best = {}
    for i, row in enumerate(csv.reader(io.StringIO(data))):
        if not row or i == 0:
            continue
        dev, seq, val = row[0], int(row[1]), row[2]
        if dev not in best or seq >= best[dev][0]:
            best[dev] = (seq, val)
    return {dev: val for dev, (seq, val) in best.items()}
