def solve(data):
    import csv,io
    best={}
    for row in csv.DictReader(io.StringIO(data)):
        k=row['id']
        t=int(row['t'])
        if k not in best or t>=best[k][0]:
            best[k]=(t,row['v'])
    return {k:best[k][1] for k in best}