def solve(data):
    import csv,io
    rows=csv.DictReader(io.StringIO(data))
    return {r["id"]:r["v"] for r in sorted(rows,key=lambda r:int(r["t"]))}
