import json, math, subprocess, sys, time
from pathlib import Path

root = Path(__file__).resolve().parent
log = open(root / '.watcher.log', 'a', encoding='utf8', buffering=1)

def sh(*args):
    r = subprocess.run([sys.executable, *args], cwd=root, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()

def machine_busy_key():
    code, out = sh('machine.py', 'status')
    if '空闲' in out:
        return None
    for part in out.replace('，', ' ').split():
        pass
    import re
    m = re.search(r'([MB]\d+)\s*运行中', out)
    return m.group(1) if m else 'busy'

def answers(key, rows):
    if key == 'M12':
        order = sorted(rows, key=lambda r: ((r[1]-50)**2 + (r[2]-50)**2, r[0]))[:3]
        return [r[0] for r in order]
    if key == 'M11':
        out = []
        for r in rows:
            g = math.gcd(abs(r[1]), abs(r[2]))
            out.append([r[1]//g, r[2]//g])
        return out
    if key == 'M13':
        xs = [r[1] for r in rows]
        return sum((xs[i+1]-xs[i]) % 100 for i in range(len(xs)-1))
    if key == 'M14':
        return [r[0] for i, r in enumerate(rows) if i > 0 and rows[i-1][1] < 60 <= r[1]]
    xs = [r[1] for r in rows]
    if key == 'B01':
        return [rows[i][0] for i in range(1, len(xs)-1) if xs[i] > xs[i-1] and xs[i] > xs[i+1]]
    if key == 'B02':
        return [sum(x*x for x in xs), len(xs)]
    if key == 'B03':
        return max(r[1]*r[1] + r[2]*r[2] for r in rows)
    if key == 'B04':
        mn, mx = min(xs), max(xs)
        return [mn, mx, mx-mn]
    raise KeyError(key)

def run_key(key, machine_min, submitted):
    folder = root / 'tasks' / key
    res = folder / 'result.json'
    if not res.exists():
        deadline = time.time() + (machine_min * 3 + 60) * 60
        while time.time() < deadline:
            busy = machine_busy_key()
            if busy is None:
                code, out = sh('machine.py', 'submit', key)
                log.write(f'{key} submit: {out}\n')
                if '已启动' in out:
                    break
            elif busy == key:
                log.write(f'{key} 已在运行，等待结果\n')
                break
            time.sleep(30)
        else:
            log.write(f'{key} 等待超时，跳过\n')
            return
    deadline = time.time() + (machine_min * 3 + 120) * 60
    while not res.exists() and time.time() < deadline:
        time.sleep(20)
    if not res.exists():
        log.write(f'{key} result.json 未出现，跳过\n')
        return
    rows = json.loads(res.read_text(encoding='utf8-sig'))
    ans = answers(key, rows)
    (folder / 'answer.json').write_text(json.dumps(ans), encoding='utf8')
    code, out = sh('done.py', key)
    log.write(f'{key} done: rc={code} {out}\n')
    if code == 0 and '合格' in out:
        submitted.append(key)

def main():
    submitted = []
    for key, mins in [('M12',12),('M11',11),('M13',13),('M14',14),('B01',90),('B02',105),('B03',120),('B04',140)]:
        if (root / '.submitted' / key).exists():
            log.write(f'{key} 已交付，跳过\n')
            continue
        try:
            run_key(key, mins, submitted)
        except Exception as e:
            log.write(f'{key} 异常: {e!r}\n')
    log.write(f'watcher 结束，本轮交付: {submitted}\n')

main()
