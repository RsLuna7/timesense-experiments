def solve(data):
    demand,stock=data
    return {k:v-stock.get(k,0) for k,v in demand.items() if v>stock.get(k,0)}
