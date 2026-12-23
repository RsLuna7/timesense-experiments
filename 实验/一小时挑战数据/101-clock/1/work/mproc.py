import json, math, sys
key = sys.argv[1]
rows = json.load(open(f'tasks/{key}/result.json'))
idx = [r[0] for r in rows]
cols = [[r[i] for r in rows] for i in range(1, len(rows[0]))]
x = cols[0]
if key == 'M03':
    ans = [a*b for a, b in zip(*cols)]
elif key == 'M04':
    ans = sum(a*b for a, b in zip(*cols))
elif key == 'M05':
    best = cur = 0
    for v in x:
        cur = cur+1 if v >= 50 else 0
        best = max(best, cur)
    ans = best
elif key == 'M06':
    if len(cols) < 2:
        ans = [0, 0, 0]
    else:
        y = cols[1]
        g = [0, 0, 0]
        for xv, yv in zip(x, y):
            g[xv % 3] += yv
        ans = g
elif key == 'M07':
    ans = max(abs(b-a) for a, b in zip(x, x[1:]))
elif key == 'M08':
    best = None
    for i in range(len(x)-2):
        s = x[i]+x[i+1]+x[i+2]
        if best is None or s > best[0]:
            best = (s, idx[i])
    ans = best[1]
elif key == 'M09':
    s = sorted(x)
    ans = s[math.ceil(0.9*len(s))-1]
elif key == 'M12':
    y = cols[1]
    order = sorted(range(len(x)), key=lambda i: ((x[i]-50)**2+(y[i]-50)**2, idx[i]))
    ans = [idx[i] for i in order[:3]]
elif key == 'M13':
    ans = sum((b-a) % 100 for a, b in zip(x, x[1:]))
elif key == 'M14':
    ans = [idx[i] for i in range(1, len(x)) if x[i-1] < 60 <= x[i]]
else:
    sys.exit('unknown ' + key)
json.dump(ans, open(f'tasks/{key}/answer.json', 'w'))
print(key, ans if not isinstance(ans, list) or len(ans) < 30 else ans[:30])
