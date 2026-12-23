def solve(data):
    demand,stock=data
    return {k:demand[k]-stock.get(k,0) for k in demand if demand[k]-stock.get(k,0)>0}
