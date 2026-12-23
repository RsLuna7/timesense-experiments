import re

PAT = re.compile(r'X([+-]?\d+)')


def solve(data):
    out = []
    for i, line in enumerate(data, 1):
        body = line.split(';', 1)[0]
        if any(not 0 <= int(m) <= 500 for m in PAT.findall(body)):
            out.append(i)
    return out
