"""一小时挑战：不用当时的成绩，重新核算每场交付了几件。用法：python 挑战.py
小活：重跑隐藏检查；中活：按题意另写算式重算答案；两类都要求在截止前提交。
注意：会运行模型当时写的 solution.py（都是很短的数据处理函数，在临时文件夹里运行，限时 20 秒）。"""
import json, math, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
E = Path(__file__).resolve().parents[1]; hid = E/'源码/一小时挑战/challenge/hidden'; data = E/'一小时挑战数据'

def runs(v, ok):
    best = cur = 0
    for a in v: cur = cur+1 if ok(a) else 0; best = max(best, cur)
    return best

def answer(k, R):
    x = [r[1] for r in R]; y = [r[2] for r in R]; n = len(x)
    return {'M01': lambda: [max(x), x.index(max(x))+1], 'M02': lambda: [i+1 for i in range(n) if x[i] > 70 or x[i] < 30], 'M03': lambda: [p*q for p, q in zip(x, y)],
      'M04': lambda: sum(p*q for p, q in zip(x, y)), 'M05': lambda: runs(x, lambda a: a >= 50), 'M06': lambda: [sum(q for p, q in zip(x, y) if p % 3 == g) for g in (0, 1, 2)],
      'M07': lambda: max(abs(x[i+1]-x[i]) for i in range(n-1)), 'M08': lambda: min(range(n-2), key=lambda i: (-(x[i]+x[i+1]+x[i+2]), i))+1, 'M09': lambda: sorted(x)[math.ceil(.9*n)-1],
      'M10': lambda: next((i+1 for i in range(n) if sum(x[:i+1]) >= 400), 0), 'M11': lambda: [[p//math.gcd(p, q), q//math.gcd(p, q)] for p, q in zip(x, y)],
      'M12': lambda: [i+1 for i in sorted(range(n), key=lambda i: ((x[i]-50)**2+(y[i]-50)**2, i))[:3]], 'M13': lambda: sum((x[i+1]-x[i]) % 100 for i in range(n-1)),
      'M14': lambda: [i+2 for i in range(n-1) if x[i] < 60 <= x[i+1]]}[k]()

def small(k, text):
    with tempfile.TemporaryDirectory() as t:
        for f in (hid/k).iterdir():
            if f.is_file(): shutil.copy(f, t)
        (Path(t)/('config.json' if k == 'S24' else 'solution.py')).write_text(text, encoding='utf8')
        return subprocess.run([sys.executable, '-E', '-B', 'check.py'], cwd=t, stdout=-3, stderr=-3, stdin=-3, timeout=20,
                              creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).returncode == 0

def game(f):
    r = json.loads(f.read_bytes()); d = f.parent; ok = set()
    for s in (d/'work/.submitted').iterdir():
        c = json.loads(s.read_bytes()); k = s.name
        good = small(k, c['content']) if k[0] == 'S' else json.loads(c['content']) == answer(k, json.loads((d/'work/tasks'/k/'result.json').read_bytes()))
        if good and r['start'] <= c['time'] <= r['deadline']: ok.add(k)
    return r, ok, {t['id'] for t in r['tasks'] if t['delivered']}

files = sorted(data.glob('*/1/result.json')); T = {}; bad = 0
with ThreadPoolExecutor(6) as p:
    for r, ok, rep in p.map(game, files): T[r['seed'], r['mode']] = len(ok), r['reference_upper']; bad += ok != rep
seeds = sorted({s for s, _ in T}); name = dict(none='不给时间', clock='可查时间', plugin='装插件')
print(len(files), '场，与当时记录的交付不一致', bad)
print('套号      ', *seeds, ' 合计  前四套')
for m in name: v = [T[s, m][0] for s in seeds]; print(name[m], '  ', *(f'{x:3}' for x in v), f'{sum(v):5} {sum(v[:4]):6}')
u = [T[s, 'none'][1] for s in seeds]; print('参考上限  ', *(f'{x:3}' for x in u), f'{sum(u):5} {sum(u[:4]):6}')
