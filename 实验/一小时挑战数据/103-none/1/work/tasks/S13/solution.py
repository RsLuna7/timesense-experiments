def solve(data):
    need,stock=data
    return {k:need[k]-stock.get(k,0) for k in need if need[k]-stock.get(k,0)>0}
