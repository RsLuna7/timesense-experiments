def solve(data):
    import csv, io
    lots = set()
    for row in csv.DictReader(io.StringIO(data)):
        if row['status'].strip().upper() == 'NG':
            lots.add(row['lot'].strip())
    return sorted(lots)
