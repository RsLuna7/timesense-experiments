def solve(data):
    import csv,io
    rows=csv.DictReader(io.StringIO(data))
    out={}
    for r in rows:
        k=r["part"].strip().upper()
        out[k]=out.get(k,0)+int(r["qty"])
    return out
