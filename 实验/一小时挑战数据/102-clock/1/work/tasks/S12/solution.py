def solve(data):
    import csv,io
    rows=csv.DictReader(io.StringIO(data))
    return sorted({r['lot'].strip() for r in rows if (r['status'] or '').strip().upper()=='NG'})
