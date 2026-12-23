def solve(data):
    import csv, io
    out = {}
    for row in csv.DictReader(io.StringIO(data)):
        key = row['part'].strip().upper()
        out[key] = out.get(key, 0) + int(row['qty'])
    return out
