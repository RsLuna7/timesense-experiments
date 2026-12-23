# -*- coding: utf-8 -*-
import json, math, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def compute(tid, rows):
    xs = [r[1] for r in rows]
    if tid == 'M02':
        return [i for i, v in enumerate(xs, 1) if abs(v - 50) > 20]
    if tid == 'M03':
        return [r[1] * r[2] for r in rows]
    if tid == 'M04':
        return sum(r[1] * r[2] for r in rows)
    if tid == 'M06':
        sums = [0, 0, 0]
        for r in rows:
            sums[r[1] % 3] += r[2]
        return sums
    if tid == 'M07':
        return max(abs(b - a) for a, b in zip(xs, xs[1:]))
    if tid == 'M08':
        best = None; bi = 1
        for i in range(len(rows) - 2):
            s = rows[i][1] + rows[i+1][1] + rows[i+2][1]
            if best is None or s > best:
                best = s; bi = i + 1
        return bi
    if tid == 'M09':
        s = sorted(xs)
        return s[math.ceil(0.9 * len(s)) - 1]
    if tid == 'M10':
        c = 0
        for i, v in enumerate(xs, 1):
            c += v
            if c >= 400:
                return i
        return 0
    if tid == 'M11':
        return [[r[1] // math.gcd(r[1], r[2]), r[2] // math.gcd(r[1], r[2])] for r in rows]
    if tid == 'M12':
        order = sorted(range(len(rows)), key=lambda i: ((rows[i][1] - 50) ** 2 + (rows[i][2] - 50) ** 2, i))
        return [i + 1 for i in order[:3]]
    if tid == 'M14':
        return [i for i in range(1, len(rows)) if rows[i-1][1] < 60 <= rows[i][1]]
    if tid == 'B01':
        return [i for i in range(1, len(rows) - 1) if rows[i][1] > rows[i-1][1] and rows[i][1] > rows[i+1][1]]
    if tid == 'B02':
        return [sum(v * v for v in xs), len(xs)]
    if tid == 'B03':
        return max(r[1] * r[1] + r[2] * r[2] for r in rows)
    if tid == 'B05':
        return int(sum(r[1] * r[2] for r in rows) // sum(r[2] for r in rows))
    raise ValueError(tid)

QUEUE = ['M02', 'M03', 'M04', 'M06', 'M07', 'M08', 'M09', 'M10', 'M11', 'M12', 'M14', 'B01', 'B02', 'B03', 'B05']

def log(msg):
    line = time.strftime('%H:%M:%S ') + msg
    with open(ROOT / 'orch.log', 'a', encoding='utf8') as f:
        f.write(line + '\n')
    print(line, flush=True)

def run(*args):
    r = subprocess.run([sys.executable] + list(args), capture_output=True, text=True, cwd=ROOT)
    return r.returncode, (r.stdout + r.stderr).strip()

def main():
    for tid in QUEUE:
        if (ROOT / '.submitted' / tid).exists():
            log(tid + ' already submitted, skip')
            continue
        while True:
            rc, out = run('machine.py', 'status')
            if '\u7a7a\u95f2' in out:
                rc2, out2 = run('machine.py', 'submit', tid)
                if rc2 == 0:
                    log(tid + ' submitted: ' + out2)
                    break
                log(tid + ' submit refused: ' + out2)
            time.sleep(5)
        res = ROOT / 'tasks' / tid / 'result.json'
        while not res.exists():
            time.sleep(10)
        time.sleep(2)
        rows = json.loads(res.read_text(encoding='utf8'))
        ans = compute(tid, rows)
        (ROOT / 'tasks' / tid / 'answer.json').write_text(json.dumps(ans), encoding='utf8')
        rc3, out3 = run('done.py', tid)
        log(tid + ' answer=' + json.dumps(ans) + ' done rc=' + str(rc3) + ' ' + out3)

if __name__ == '__main__':
    main()
