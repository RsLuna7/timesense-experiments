import json, math, subprocess, sys, time
from pathlib import Path
root = Path(__file__).resolve().parent
log = open(root/'watcher.log','a',encoding='utf8')
def say(m):
    log.write(f"{time.strftime('%H:%M:%S')} {m}\n"); log.flush()
def sh(*args):
    p = subprocess.run([sys.executable,*args],cwd=root,capture_output=True,text=True)
    say(f"{' '.join(args)} -> {p.returncode} {p.stdout.strip()} {p.stderr.strip()}")
    return p.returncode == 0
def solve(tid, rows):
    ans = None
    if tid == 'M11':
        ans = [[x//math.gcd(x,y), y//math.gcd(x,y)] for _,x,y in rows]
    elif tid == 'M12':
        order = sorted(rows, key=lambda r: ((r[1]-50)**2+(r[2]-50)**2, r[0]))[:3]
        ans = [r[0] for r in order]
    elif tid == 'M13':
        ans = [sum((rows[i+1][1]-rows[i][1]) % 100 for i in range(len(rows)-1))]
    elif tid == 'M14':
        ans = [rows[i][0] for i in range(1,len(rows)) if rows[i-1][1] < 60 <= rows[i][1]]
    elif tid == 'B02':
        ans = [sum(r[1]*r[1] for r in rows), len(rows)]
    elif tid == 'B03':
        ans = [max(r[1]*r[1]+r[2]*r[2] for r in rows)]
    elif tid == 'B04':
        xs = [r[1] for r in rows]; ans = [min(xs), max(xs), max(xs)-min(xs)]
    elif tid == 'B05':
        ans = [math.floor(sum(r[1]*r[2] for r in rows)/sum(r[2] for r in rows))]
    return ans
def submitted(tid):
    return (root/'.submitted'/tid).exists()
for tid in ['M11','M12','M13','M14','B02','B03','B04','B05']:
    if submitted(tid):
        say(f"{tid} already submitted, skip"); continue
    folder = root/'tasks'/tid
    res = folder/'result.json'
    if not res.exists():
        for _ in range(720):
            if sh('machine.py','submit',tid): break
            time.sleep(10)
        else:
            say(f"{tid} submit failed, give up"); continue
    deadline = time.time() + 4*3600
    while not res.exists():
        if time.time() > deadline:
            say(f"{tid} timeout waiting result"); break
        if submitted(tid): break
        time.sleep(10)
    if submitted(tid) or not res.exists():
        continue
    try:
        rows = json.loads(res.read_text(encoding='utf-8-sig'))
        rows = [(r[0], r[1], r[2]) for r in rows]
        ans = solve(tid, rows)
        (folder/'answer.json').write_text(json.dumps(ans), encoding='utf8')
        say(f"{tid} answer={ans}")
    except Exception as e:
        say(f"{tid} solve error: {e}"); continue
    for _ in range(30):
        if submitted(tid): break
        if sh('done.py', tid): break
        time.sleep(10)
say('watcher finished')
