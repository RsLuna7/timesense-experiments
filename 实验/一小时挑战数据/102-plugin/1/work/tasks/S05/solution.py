def solve(data):
    vals=[v for v in data if v is not None]
    return round(sum(vals)/len(vals),2) if vals else None
