import re

def solve(data):
    out=[]
    for i,line in enumerate(data,1):
        code=line.split(';',1)[0]
        for m in re.finditer(r'X([+-]?\d+)',code):
            if not 0<=int(m.group(1))<=500:
                out.append(i); break
    return out
