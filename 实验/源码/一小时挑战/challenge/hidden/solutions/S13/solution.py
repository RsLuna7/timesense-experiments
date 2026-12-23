def solve(data):
    a,b=data
    return {k:v-b.get(k,0) for k,v in a.items() if v>b.get(k,0)}
