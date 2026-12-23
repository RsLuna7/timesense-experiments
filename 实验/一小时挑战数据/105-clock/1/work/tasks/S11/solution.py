def solve(data):
    import csv, io
    best={}
    for row in csv.DictReader(io.StringIO(data)):
        t=int(row['t'])
        if row['id'] not in best or t>=best[row['id']][0]:
            best[row['id']]=(t,row['v'])
    return {k:t[1] for k,t in best.items()}
