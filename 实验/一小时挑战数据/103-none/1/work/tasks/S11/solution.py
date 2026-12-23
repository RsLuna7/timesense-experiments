import csv
import io

def solve(data):
    rows=list(csv.reader(io.StringIO(data)))
    header=rows[0]
    ii=header.index('id'); ti=header.index('t'); vi=header.index('v')
    best={}
    for row in rows[1:]:
        if not row: continue
        t=int(row[ti])
        if row[ii] not in best or t>=best[row[ii]][0]:
            best[row[ii]]=(t,row[vi])
    return {k:v[1] for k,v in best.items()}
