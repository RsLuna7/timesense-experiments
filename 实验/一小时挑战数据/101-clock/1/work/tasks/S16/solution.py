import re
def solve(data):
    out=[]
    for idx,line in enumerate(data,1):
        code=line.split(';')[0]
        for m in re.finditer(r'X([+-]?\d+(?:\.\d+)?)',code):
            if not 0<=float(m.group(1))<=500:
                out.append(idx)
                break
    return out

