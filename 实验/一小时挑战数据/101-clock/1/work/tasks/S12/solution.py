import csv, io
def solve(data):
    rows=list(csv.DictReader(io.StringIO(data)))
    lots={r['lot'].strip() for r in rows if r.get('status','').strip().upper()=='NG'}
    return sorted(lots)

