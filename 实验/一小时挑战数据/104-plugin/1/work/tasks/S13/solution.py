def solve(data):
    demand,stock=data
    return {k:d-stock.get(k,0) for k,d in demand.items() if d-stock.get(k,0)>0}
