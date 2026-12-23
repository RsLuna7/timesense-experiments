def solve(data):
    import re
    return [i for i,s in enumerate(data,1) if any(not 0<=float(v)<=500 for v in re.findall(r"X([+-]?[0-9.]+)",s.split(";")[0]))]
