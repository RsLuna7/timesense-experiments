def solve(data):
    import csv,io
    rows=csv.DictReader(io.StringIO(data))
    return sorted({r["lot"] for r in rows if r["status"].strip().upper()=="NG"})
