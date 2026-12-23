def solve(data):
    import csv, io
    out=[]
    for row in csv.reader(io.StringIO(data)):
        if len(row)<2: continue
        n,u=row[0].strip(),row[1].strip().lower()
        try: v=float(n)
        except ValueError: continue
        if u=='in': out.append(round(v*25.4,3))
        elif u=='mm': out.append(round(v,3))
    return out
