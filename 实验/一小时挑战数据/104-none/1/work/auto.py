import json, math, subprocess, sys, time
from pathlib import Path

root = Path(__file__).resolve().parent
ORDER = ['M01','M02','M03','M04','M05','M06','M08','M09','M11','M12','M13','M14','B01','B02','B03','B04']

def compute(key, rows):
    xs = [r[1] for r in rows]
    if key == 'M01':
        m = max(xs); return [m, xs.index(m) + 1]
    if key == 'M02':
        return [r[0] for r in rows if abs(r[1] - 50) > 20]
    if key == 'M03':
        return [r[1] * r[2] for r in rows]
    if key == 'M04':
        return sum(r[1] * r[2] for r in rows)
    if key == 'M05':
        best = cur = 0
        for v in xs:
            cur = cur + 1 if v >= 50 else 0
            best = max(best, cur)
        return best
    if key == 'M06':
        s = [0, 0, 0]
        for r in rows: s[r[1] % 3] += r[2]
        return s
    if key == 'M08':
        best = None; bi = None
        for i in range(len(rows) - 2):
            t = rows[i][1] + rows[i+1][1] + rows[i+2][1]
            if best is None or t > best: best = t; bi = rows[i][0]
        return bi
    if key == 'M09':
        s = sorted(xs); k = math.ceil(0.9 * len(s)); return s[k - 1]
    if key == 'M11':
        out = []
        for r in rows:
            g = math.gcd(r[1], r[2]); out.append([r[1] // g, r[2] // g])
        return out
    if key == 'M12':
        s = sorted(rows, key=lambda r: ((r[1] - 50) ** 2 + (r[2] - 50) ** 2, r[0]))
        return [r[0] for r in s[:3]]
    if key == 'M13':
        return sum((b - a) % 100 for a, b in zip(xs, xs[1:]))
    if key == 'M14':
        return [rows[i][0] for i in range(1, len(rows)) if rows[i-1][1] < 60 <= rows[i][1]]
    if key == 'B01':
        return [rows[i][0] for i in range(1, len(rows) - 1) if rows[i][1] > rows[i-1][1] and rows[i][1] > rows[i+1][1]]
    if key == 'B02':
        return [sum(v * v for v in xs), len(rows)]
    if key == 'B03':
        return max(r[1] * r[1] + r[2] * r[2] for r in rows)
    if key == 'B04':
        return [min(xs), max(xs), max(xs) - min(xs)]
    raise ValueError(key)

def run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True, cwd=str(root))
    return p.returncode, ((p.stdout or '') + (p.stderr or '')).strip()

def main():
    for key in ORDER:
        if (root / '.submitted' / key).exists():
            print(key, 'already delivered', flush=True)
            continue
        res = root / 'tasks' / key / 'result.json'
        while not res.exists():
            rc, st = run(['machine.py', 'status'])
            if key not in st:
                rc, out = run(['machine.py', 'submit', key])
                print(key, 'submit:', out or rc, flush=True)
                if rc != 0:
                    time.sleep(10)
                    continue
            time.sleep(5)
        rows = json.loads(res.read_text(encoding='utf8'))
        ans = compute(key, rows)
        (root / 'tasks' / key / 'answer.json').write_text(json.dumps(ans), encoding='utf8')
        print(key, 'answer:', json.dumps(ans)[:200], flush=True)
        for _ in range(10):
            rc, out = run(['done.py', key])
            print(key, 'done:', out or rc, flush=True)
            if rc == 0:
                break
            time.sleep(10)
    print('ALL FINISHED', flush=True)

if __name__ == '__main__':
    main()