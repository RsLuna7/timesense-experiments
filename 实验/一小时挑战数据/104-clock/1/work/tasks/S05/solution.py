def solve(data):
    x=[i for i in data if i is not None]
    return round(sum(x)/len(x),2) if x else None
