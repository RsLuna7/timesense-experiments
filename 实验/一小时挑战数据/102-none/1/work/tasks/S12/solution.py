def solve(data):
    import csv, io
    lots=set()
    for row in csv.reader(io.StringIO(data)):
        if len(row)<2: continue
        lot,status=row[0].strip(),row[1].strip().upper()
        if status=='NG': lots.add(lot)
    return sorted(lots)
