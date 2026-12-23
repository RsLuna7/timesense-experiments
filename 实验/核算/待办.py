"""待办任务：方案里的四个主要比较（Holm）和次要比较。用法：python 待办.py 文件.jsonl"""
import sys
from recheck import *
R = load(sys.argv[1])
def holm(p):
    o = sorted(p, key=p.get); out, last = {}, 0
    for i, k in enumerate(o): last = max(last, min(1, (len(o)-i)*p[k])); out[k] = last
    return out
def line(pairs, corr):
    q = {b: paired(R, 'F', b) for b in pairs if any(r['arm'] == b for r in R)}; h = holm({k: v['p'] for k, v in q.items()})
    for k, v in q.items(): print(f"F-{k:20} {v['diff']*100:+5.1f} [{v['lo']*100:+.1f}, {v['hi']*100:+.1f}] p={v['p']:.4f}"+(f" Holm {h[k]:.4f}" if corr else ''))
print('主要：'); line(['B', 'C', 'program_short', 'score_then_program'], True); print('次要：'); line(['E', 'P', 'program_random'], False)
if __name__ == '__main__' and len(sys.argv) > 2:   # 前 1551 场（8080，f16）与其余（8081，f16）是否一致
    a, b = R[:1551], R[1551:]
    for n, X in (('前半', a), ('后半', b)): print(n, len(X), {k: round(float(np.mean([r['S'] for r in X if r['arm'] == k])), 3) for k in ('B', 'E', 'F', 'P', 'score_then_program')})
