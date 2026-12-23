def solve(data):
    t=[int(s.split()[0]) for s in data.splitlines()]
    return sum(b-a for a,b in zip(t[::2],t[1::2]))
