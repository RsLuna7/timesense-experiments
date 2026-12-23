import csv, io

def solve(data):
    out=[]
    for row in csv.DictReader(io.StringIO(data)):
        v=float(row['n'])
        if row['u'].strip()=='in':
            v*=25.4
        out.append(round(v,3))
    return out
