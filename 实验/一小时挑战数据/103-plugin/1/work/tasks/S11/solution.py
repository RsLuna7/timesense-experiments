import csv, io
def solve(data):
    best={}
    for row in csv.DictReader(io.StringIO(data)):
        key=row['id']
        t=int(row['t'])
        if key not in best or t>=best[key][0]:
            best[key]=(t,row['v'])
    return {k:v for k,(t,v) in best.items()}
