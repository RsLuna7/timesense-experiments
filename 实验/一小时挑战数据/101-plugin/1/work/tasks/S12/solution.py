import csv,io
def solve(data):
    lots=set()
    for row in csv.DictReader(io.StringIO(data)):
        if (row.get('status') or '').strip().lower()=='ng':
            lots.add((row.get('lot') or '').strip())
    return sorted(lots)
