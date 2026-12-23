def solve(data):
    import csv
    import io
    out = []
    for row in csv.reader(io.StringIO(data)):
        if not row or row[0].strip().lower() == 'n':
            continue
        val = float(row[0])
        if row[1].strip().lower() == 'in':
            val *= 25.4
        out.append(round(val, 3))
    return out
