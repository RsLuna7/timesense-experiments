import re

def solve(data):
    out=[]
    for idx, line in enumerate(data, 1):
        code = line.split(';', 1)[0]
        bad = False
        for m in re.finditer(r'X([+-]?\d*\.?\d+)', code):
            v = float(m.group(1))
            if v < 0 or v > 500:
                bad = True
                break
        if bad:
            out.append(idx)
    return out
