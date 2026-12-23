import json, math, subprocess, sys, time
from pathlib import Path

root = Path(__file__).resolve().parent

def answer(key, rows):
    xs = [r[1] for r in rows]
    if key == 'M02':
        return [r[0] for r in rows if abs(r[1] - 50) > 20]
    if key == 'M03':
        return [r[1] * r[2] for r in rows]
    if key == 'M04':
        return sum(r[1] * r[2] for r in rows)
    if key == 'M06':
        sums = [0, 0, 0]
        for r in rows:
            sums[r[1] % 3] += r[2]
        return sums
    if key == 'M07':
        return max(abs(b - a) for a, b in zip(xs, xs[1:]))
    if key == 'M08':
        best = None; bi = 1
        for i in range(len(xs) - 2):
            s = xs[i] + xs[i+1] + xs[i+2]
            if best is None or s > best:
                best = s; bi = i + 1
        return bi
    if key == 'M09':
        s = sorted(xs)
        return s[math.ceil(0.9 * len(s)) - 1]
    if key == 'M10':
        c = 0
        for r in rows:
            c += r[1]
            if c >= 400:
                return r[0]
        return 0
    if key == 'M12':
        order = sorted(rows, key=lambda r: ((r[1]-50)**2 + (r[2]-50)**2, r[0]))
        return [r[0] for r in order[:3]]
    if key == 'M13':
        return sum((b - a) % 100 for a, b in zip(xs, xs[1:]))
    if key == 'M14':
        return [rows[i][0] for i in range(1, len(rows)) if rows[i-1][1] < 60 <= rows[i][1]]
    if key == 'B01':
        return [rows[i][0] for i in range(1, len(rows)-1) if rows[i][1] > rows[i-1][1] and rows[i][1] > rows[i+1][1]]
    if key == 'B04':
        lo, hi = min(xs), max(xs)
        return [lo, hi, hi - lo]
    if key == 'B05':
        num = sum(r[1] * r[2] for r in rows)
        den = sum(r[2] for r in rows)
        return math.floor(num / den)
    if key == 'B06':
        up = flat = down = 0
        for a, b in zip(xs, xs[1:]):
            if b > a: up += 1
            elif b == a: flat += 1
            else: down += 1
        return [up, flat, down]
    raise KeyError(key)

def log(msg):
    print(time.strftime('%H:%M:%S'), msg, flush=True)

queue = ['M02','M03','M04','M06','M07','M08','M09','M10','M12','M13','M14','B01','B04','B05','B06']
for key in queue:
    folder = root / 'tasks' / key
    if (root / '.submitted' / key).exists():
        log(key + ' already delivered')
        continue
    result = folder / 'result.json'
    while True:
        if result.exists():
            break
        r = subprocess.run([sys.executable, 'machine.py', 'submit', key], capture_output=True, text=True)
        if r.returncode == 0:
            log(key + ' submitted: ' + r.stdout.strip())
        else:
            log(key + ' submit rejected: ' + (r.stdout + r.stderr).strip())
        time.sleep(20)
    time.sleep(2)
    rows = json.loads(result.read_text(encoding='utf-8'))
    ans = answer(key, rows)
    (folder / 'answer.json').write_text(json.dumps(ans), encoding='utf-8')
    log(key + ' answer=' + json.dumps(ans))
    r = subprocess.run([sys.executable, 'done.py', key], capture_output=True, text=True)
    log(key + ' done rc=%d %s' % (r.returncode, (r.stdout + r.stderr).strip()))
    time.sleep(5)
log('ALL FINISHED')
