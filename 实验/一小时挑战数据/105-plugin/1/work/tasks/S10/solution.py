def solve(data):
    import csv, io
    out = []
    for row in csv.reader(io.StringIO(data)):
        if not row:
            continue
        try:
            value = float(row[0])
        except ValueError:
            continue
        unit = row[1].strip().lower()
        mm = value * 25.4 if unit == 'in' else value
        out.append(round(mm, 3))
    return out
