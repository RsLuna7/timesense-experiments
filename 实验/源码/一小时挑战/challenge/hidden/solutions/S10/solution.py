def solve(data):
    import csv,io
    rows=csv.DictReader(io.StringIO(data))
    return [round(float(r["n"])*(25.4 if r["u"]=="in" else 1),3) for r in rows]
