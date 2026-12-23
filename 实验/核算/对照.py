"""R 组（每步原样重列题目、不更新进度）与实验一同题配对。用法：python 对照.py 0 R组.jsonl"""
import sys, glob, os
from collections import Counter
import numpy as np
from recheck import load, check, paired
w = int(sys.argv[1]); base = '../本地Qwen/实验一/'
old = [r for f in sorted(glob.glob(base+'*.jsonl')) if 'error' not in f for r in load(f) if r['wording'] == w]
new = load(sys.argv[2]); assert all(r['wording'] == w and r['arm'] == 'R' for r in new)
keys = lambda rows: Counter((r['seed'], r['ratio'], r['arm']) for r in rows)
print('R 组', len(new), '场，重复', sum(v-1 for v in keys(new).values()), '，不一致', check(new) or 0)
want = {(r['seed'], r['ratio']) for r in old if r['arm'] == 'E'}
print('与 E 组题目相同：', want == {(r['seed'], r['ratio']) for r in new}, '；实验一旧组', len(old), '场')
same = {(r['seed'], r['ratio']): (r['cost'], r['points'], r['budget'], r['best']) for r in old if r['arm'] == 'E'}
print('题目内容不同的场次', sum(same.get((r['seed'], r['ratio'])) != (r['cost'], r['points'], r['budget'], r['best']) for r in new))
rows = old+new
for a in 'BDREF':
    R = [r for r in rows if r['arm'] == a]
    iv = sum(s['kind'] == 'invalid' for r in R for s in r['steps'])
    print(f"{a}  平均 {np.mean([r['S'] for r in R]):.3f}  分档 "+' '.join(f"{q}:{np.mean([r['S'] for r in R if r['ratio'] == q]):.3f}" for q in sorted({r['ratio'] for r in R}))+f"  0分场 {np.mean([r['score'] == 0 for r in R]):.1%}  无效回答 {iv}  场数 {len(R)}")
res = {}
for a, b in (('E', 'R'), ('R', 'D'), ('E', 'D'), ('F', 'R')):
    q = res[a+b] = paired(rows, a, b); print(f"{a}-{b}: {q['diff']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}] p={q['p']:.4f} n={q['n']}")
p = sorted((res[k]['p'], k) for k in ('ER', 'RD')); print('Holm：', {p[0][1]: min(1, 2*p[0][0]), p[1][1]: min(1, max(2*p[0][0], p[1][0]))})
