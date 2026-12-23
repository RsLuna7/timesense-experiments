def solve(data):
    x=[i for i in data if i]
    return round(sum(x)/len(x),2) if x else None
