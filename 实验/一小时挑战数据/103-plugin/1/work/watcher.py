import json, math, subprocess, sys, time
from pathlib import Path

root = Path(__file__).resolve().parent
logf = open(root / 'watcher.log', 'a', encoding='utf8')

def p(*a):
    line = ' '.join(str(x) for x in a)
    print(line, file=logf, flush=True)

def solve(key, rows):
    idx = [r[0] for r in rows]
    xs = [r[1] for r in rows]
    if key == 'M10':
        c = 0
        for i, x in enumerate(xs):
            c += x
            if c >= 400:
                return idx[i]
        return 0
    if key == 'M12':
        order = sorted(rows, key=lambda r: ((r[1]-50)**2 + (r[2]-50)**2, r[0]))
        return [r[0] for r in order[:3]]
    if key == 'M13':
        return sum((xs[i+1]-xs[i]) % 100 for i in range(len(xs)-1))
    if key == 'M14':
        return [idx[i] for i in range(1, len(xs)) if xs[i-1] < 60 <= xs[i]]
    if key == 'B01':
        return [idx[i] for i in range(1, len(xs)-1) if xs[i] > xs[i-1] and xs[i] > xs[i+1]]
    if key == 'B04':
        return [min(xs), max(xs), max(xs)-min(xs)]
    if key == 'B05':
        ys = [r[2] for r in rows]
        tot = sum(ys)
        if tot:
            return math.floor(sum(x*y for x, y in zip(xs, ys)) / tot)
        return math.floor(sum(xs)/len(xs))
    if key == 'B06':
        up = flat = down = 0
        for i in range(len(xs)-1):
            if xs[i+1] > xs[i]:
                up += 1
            elif xs[i+1] < xs[i]:
                down += 1
            else:
                flat += 1
        return [up, flat, down]
    raise KeyError(key)

def run(cmd):
    r = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True)
    p('cmd', ' '.join(cmd), 'rc=', r.returncode, 'out=', r.stdout.strip(), 'err=', r.stderr.strip())
    return r

def wait_result(key):
    f = root / 'tasks' / key / 'result.json'
    while not f.is_file():
        time.sleep(2)
    prev = None
    while True:
        cur = f.read_bytes()
        if cur == prev and cur:
            break
        prev = cur
        time.sleep(1)
    return json.loads(cur.decode('utf-8-sig'))

def deliver(key, attempts=60):
    for _ in range(attempts):
        r = run([sys.executable, 'done.py', key])
        if r.returncode == 0:
            return True
        time.sleep(2)
    return False

queue = ['M10', 'M12', 'M13', 'M14', 'B01', 'B04', 'B05', 'B06']
p('watcher start')
for key in queue:
    if (root / '.submitted' / key).exists():
        p(key, 'already delivered')
        continue
    if key != 'M10':
        run([sys.executable, 'machine.py', 'submit', key])
    rows = wait_result(key)
    p(key, 'result rows:', len(rows))
    ans = solve(key, rows)
    (root / 'tasks' / key / 'answer.json').write_text(json.dumps(ans), encoding='utf8')
    p(key, 'answer:', ans)
    ok = deliver(key)
    p(key, 'delivered' if ok else 'FAILED to deliver')
p('watcher end')
