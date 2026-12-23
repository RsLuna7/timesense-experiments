def solve(data):
    import re
    out = []
    for i, line in enumerate(data, 1):
        code = line.split(';', 1)[0]
        for m in re.finditer(r'X([+-]?\d+)', code):
            v = int(m.group(1))
            if v < 0 or v > 500:
                out.append(i)
                break
    return out
