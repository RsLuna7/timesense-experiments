def solve(data):
    demand,stock=data
    out={}
    for k,v in demand.items():
        short=v-stock.get(k,0)
        if short>0: out[k]=short
    return out
