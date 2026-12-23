def solve(data):
    import re
    out=[]
    for i, line in enumerate(data, 1):
        code = line.split(';', 1)[0]
        for m in re.finditer(r'X([-+]?\d+(?:\.\d+)?)', code):
            if not (0 <= float(m.group(1)) <= 500):
                out.append(i)
                break
    return out
