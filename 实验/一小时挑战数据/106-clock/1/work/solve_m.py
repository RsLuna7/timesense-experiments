import json
import sys
from math import gcd

key = sys.argv[1]
rows = json.load(open(f'tasks/{key}/result.json'))
if key == 'M03':
    ans = [r[1] * r[2] for r in rows]
elif key == 'M04':
    ans = sum(r[1] * r[2] for r in rows)
elif key == 'M05':
    best = cur = 0
    for r in rows:
        cur = cur + 1 if r[1] >= 50 else 0
        best = max(best, cur)
    ans = best
elif key == 'M06':
    tot = [0, 0, 0]
    for r in rows:
        tot[r[1] % 3] += r[2]
    ans = tot
elif key == 'M07':
    ans = max(abs(b[1] - a[1]) for a, b in zip(rows, rows[1:]))
elif key == 'M08':
    best_i, best_s = 0, None
    for i in range(len(rows) - 2):
        s = rows[i][1] + rows[i + 1][1] + rows[i + 2][1]
        if best_s is None or s > best_s:
            best_i, best_s = rows[i][0], s
    ans = best_i
elif key == 'M09':
    import math
    xs = sorted(r[1] for r in rows)
    ans = xs[math.ceil(0.9 * len(xs)) - 1]
elif key == 'M11':
    ans = []
    for r in rows:
        g = gcd(r[1], r[2])
        ans.append([r[1] // g, r[2] // g])
elif key == 'M12':
    ans = [r[0] for r in sorted(rows, key=lambda r: ((r[1] - 50) ** 2 + (r[2] - 50) ** 2, r[0]))[:3]]
elif key == 'M14':
    ans = [r[0] for a, r in zip(rows, rows[1:]) if a[1] < 60 <= r[1]]
else:
    sys.exit('unknown key')
json.dump(ans, open(f'tasks/{key}/answer.json', 'w'))
print(key, ans)
