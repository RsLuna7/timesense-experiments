def solve(data):
    import re
    bad=[]
    for idx,line in enumerate(data,1):
        code=line.split(';',1)[0]
        for m in re.finditer(r'X([+-]?\d+)',code):
            v=int(m.group(1))
            if v<0 or v>500:
                bad.append(idx)
                break
    return bad
