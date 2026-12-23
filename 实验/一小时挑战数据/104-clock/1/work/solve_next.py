import json, math, sys
from pathlib import Path

def answer_for(key, rows):
    if key == 'M11':
        out = []
        for _, x, y in rows:
            g = math.gcd(x, y)
            out.append([x // g, y // g])
        return out
    if key == 'M12':
        def dist(r):
            _, x, y = r
            return (x - 50) ** 2 + (y - 50) ** 2
        order = sorted(rows, key=lambda r: (dist(r), r[0]))
        return [r[0] for r in order[:3]]
    if key == 'M13':
        xs = [r[1] for r in rows]
        return sum((b - a) % 100 for a, b in zip(xs, xs[1:]))
    if key == 'M14':
        xs = [r[1] for r in rows]
        return [rows[i][0] for i in range(1, len(rows)) if xs[i - 1] < 60 <= xs[i]]
    if key == 'B01':
        xs = [r[1] for r in rows]
        return [rows[i][0] for i in range(1, len(xs) - 1) if xs[i] > xs[i - 1] and xs[i] > xs[i + 1]]
    if key == 'B02':
        xs = [r[1] for r in rows]
        return [sum(v * v for v in xs), len(xs)]
    if key == 'B03':
        return max(x * x + y * y for _, x, y in rows)
    if key == 'B04':
        xs = [r[1] for r in rows]
        return [min(xs), max(xs), max(xs) - min(xs)]
    raise SystemExit('unknown key ' + key)

key = sys.argv[1]
rows = json.loads(Path('tasks', key, 'result.json').read_text(encoding='utf8'))
ans = answer_for(key, rows)
Path('tasks', key, 'answer.json').write_text(json.dumps(ans), encoding='utf8')
print(key, 'answer:', json.dumps(ans))
