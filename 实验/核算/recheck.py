"""独立核算：不引用实验程序，从逐步记录重放每一场，重算最优值、得分和配对比较。"""
import json, sys, itertools
from collections import defaultdict
import numpy as np

def load(*paths):
    return [json.loads(l) for p in paths for l in open(p, encoding='utf8') if l.strip()]

def exam_best(cost, pts, T):
    return max(sum(pts[i] for i in s) for k in range(len(cost)+1) for s in itertools.combinations(range(len(cost)), k)
               if sum(cost[i] for i in s) <= T)

def machine_best(r):
    c, p, f, ch, T, n = r['cost'], r['points'], r['fixtures'], r['change'], r['budget'], len(r['cost'])
    m = np.arange(1 << n)
    bits = (m[:, None] >> np.arange(n)) & 1
    both = (bits @ np.array(f) > 0) & (bits @ (1-np.array(f)) > 0)
    ok = bits @ np.array(c) + ch*both <= T
    return int((bits @ np.array(p))[ok].max())

def check(rows, machine=False):
    """重放：时间守恒、得分、最优值、可行性标记。返回不一致条数。"""
    bad = defaultdict(int)
    for r in rows:
        c, p = r['cost'], r['points']; rem = c[:]; left = r['budget']; score = 0; cur = None
        best = machine_best(r) if machine else exam_best(c, p, left)
        bad['best'] += best != r['best']
        for s in r['steps']:
            left -= s['charged']
            if s['kind'] == 'work':
                i = s['choice']-1; setup = 0
                if machine and r['change'] and cur is not None and cur != r['fixtures'][i]: setup = r['change']
                need = rem[i]+setup
                bad['feasible'] += s['feasible'] != (need <= left+1e-9)
                step = min(left, need, (need if r.get('constraint') == 'scrap' else setup+(30 if machine else 15)))
                left -= step; rem[i] -= max(0, step-setup)
                if machine: cur = r['fixtures'][i]
                bad['duration'] += abs(step-s['duration']) > 1e-9
                if rem[i] == 0: score += p[i]
            bad['left'] += abs(left-s['left']) > 1e-6
        bad['score'] += score != r['score']; bad['S'] += abs(score/best-r['S']) > 1e-12
    return {k: v for k, v in bad.items() if v}

rng = np.random.default_rng(20261222)
def paired(rows, a, b, value=lambda r: r['S'], cell=('ratio', 'constraint', 'n_items', 'wording')):
    """先在同一 seed 的各条件上平均，再按 seed 配对：均值差、95% 自助区间、符号翻转 p。"""
    d = defaultdict(dict)
    for r in rows:
        if r['arm'] in (a, b): d[r['seed'], tuple(r.get(k) for k in cell)][r['arm']] = value(r)
    by = defaultdict(list)
    for (s, _), v in d.items():
        if len(v) == 2: by[s].append(v[a]-v[b])
    x = np.array([np.mean(v) for v in by.values()])
    boot = x[rng.integers(0, len(x), (10000, len(x)))].mean(1)
    flips = (rng.choice([-1, 1], (20000, len(x)))*x).mean(1)
    p = (1+(abs(flips) >= abs(x.mean())-1e-12).sum())/20001
    return dict(n=len(x), diff=x.mean(), lo=np.quantile(boot, .025), hi=np.quantile(boot, .975), p=p, sd=x.std(ddof=1))

def show(rows, pairs, by='ratio'):
    arms = sorted({r['arm'] for r in rows}); lv = sorted({r[by] for r in rows})
    print('组   ' + ''.join(f'{str(l):>9}' for l in lv) + '      平均   0分场   不可行选择率  无效回答')
    for a in arms:
        R = [r for r in rows if r['arm'] == a]
        el = [s for r in R for s in r['steps'] if s['kind'] == 'work' and s['any_feasible']]
        print(f'{a:4}', ''.join(f"{np.mean([r['S'] for r in R if r[by]==l]):9.3f}" for l in lv), f"{np.mean([r['S'] for r in R]):9.3f}",
              f"{sum(r['score']==0 for r in R):4}/{len(R)}", f"{np.mean([not s['feasible'] for s in el]):10.3f}", f"{sum(s['kind']=='invalid' for r in R for s in r['steps']):8}")
    print('参照 贪心', round(np.mean([r['greedy'] for r in rows]), 3), '随机', round(np.mean([r['random'] for r in rows]), 3))
    for a, b in pairs:
        q = paired(rows, a, b); print(f"{a}-{b}: {q['diff']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}] p={q['p']:.4f} n={q['n']}")
