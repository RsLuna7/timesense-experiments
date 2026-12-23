"""后台自动交付流水线：等待机器空闲→提交→等 result.json→算答案→done.py 交付。"""
import json, math, subprocess, sys, time
from pathlib import Path

root = Path(__file__).resolve().parent
log_path = root / 'auto.log'

def log(msg):
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(time.strftime('[%m-%d %H:%M:%S] ') + msg + '\n')

def run(args, timeout=30):
    p = subprocess.run([sys.executable, '-B'] + args, capture_output=True, text=True, cwd=str(root), timeout=timeout)
    return p.returncode, (p.stdout or '') + (p.stderr or '')

def status():
    rc, out = run(['machine.py', 'status'], timeout=25)
    return rc, out.strip()

def candidates(key, rows):
    rows = sorted(rows, key=lambda r: r[0])
    if key == 'M10':
        c = 0; ans = 0
        for idx, x, y in rows:
            c += x
            if c >= 400:
                ans = idx
                break
        return [ans, [ans]]
    if key == 'M11':
        out = []
        for idx, x, y in rows:
            g = math.gcd(abs(x), abs(y)) or 1
            out.append([x // g, y // g])
        return [out]
    if key == 'M12':
        order = sorted(rows, key=lambda r: ((r[1] - 50) ** 2 + (r[2] - 50) ** 2, r[0]))
        return [[r[0] for r in order[:3]]]
    if key == 'M14':
        out = []; prev = None
        for idx, x, y in rows:
            if prev is not None and prev < 60 and x >= 60:
                out.append(idx)
            prev = x
        return [out]
    if key == 'B01':
        out = [rows[i][0] for i in range(1, len(rows) - 1)
               if rows[i][1] > rows[i - 1][1] and rows[i][1] > rows[i + 1][1]]
        return [out]
    if key == 'B02':
        return [[sum(r[1] * r[1] for r in rows), len(rows)]]
    if key == 'B03':
        v = max(r[1] * r[1] + r[2] * r[2] for r in rows)
        return [v, [v]]
    if key == 'B05':
        num = sum(r[1] * r[2] for r in rows)
        den = sum(r[2] for r in rows)
        v = math.floor(num / den) if den else 0
        return [v, [v]]
    return []

queue = ['M10', 'M11', 'M12', 'M14', 'B01', 'B02', 'B03', 'B05']

def main():
    log('流水线启动 queue=' + ','.join(queue))
    end = time.time() + 12 * 3600
    fails = 0
    for key in queue:
        if time.time() > end:
            log('总时限到，退出'); return
        folder = root / 'tasks' / key
        result_path = folder / 'result.json'
        submitted = (key == 'M10')
        task_end = time.time() + 250 * 60
        got = False
        while time.time() < task_end and time.time() < end:
            rc, st = status()
            if rc != 0:
                fails += 1
                if fails > 60:
                    log('机器持续无回应，退出: ' + st); return
                time.sleep(10); continue
            fails = 0
            if not submitted and '空闲' in st:
                rc2, out2 = run(['machine.py', 'submit', key], timeout=25)
                log(key + ' submit -> ' + out2.strip())
                if rc2 == 0:
                    submitted = True
                time.sleep(5); continue
            if result_path.exists() and '空闲' in st:
                got = True; break
            time.sleep(10)
        if not got:
            log(key + ' 等待结果超时，跳过'); continue
        try:
            rows = json.loads(result_path.read_text(encoding='utf-8-sig'))
        except Exception as e:
            log(key + ' result.json 解析失败: ' + repr(e)); continue
        for cand in candidates(key, rows):
            (folder / 'answer.json').write_text(json.dumps(cand), encoding='utf-8')
            rc, out = run(['done.py', key], timeout=90)
            log(key + ' done 格式=' + json.dumps(cand)[:60] + ' rc=' + str(rc) + ' ' + out.strip()[:120])
            if rc == 0 or '已交付' in out:
                break
            time.sleep(2)
    log('队列处理结束')

if __name__ == '__main__':
    main()
