def solve(data):
    best=cur=0
    for token in data.split():
        if int(token)>80:
            cur+=1
            best=max(best,cur)
        else:
            cur=0
    return best
