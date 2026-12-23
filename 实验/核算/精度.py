"""缓存精度敏感性检查：同题同组，q8_0 对 f16。用法：python 精度.py q8.jsonl f16.jsonl [q8 文件跳过前几行]"""
import sys
import numpy as np
from recheck import load
a = load(sys.argv[1])[int(sys.argv[3]) if len(sys.argv) > 3 else 0:]; b = load(sys.argv[2])
key = lambda r: (r['seed'], r['ratio'], r['arm'], r.get('n_items'), r.get('constraint'), r.get('noise'), r['wording'])
B = {key(r): r for r in b}; pairs = [(r, B[key(r)]) for r in a if key(r) in B and not r['arm'].startswith('program_')]
seq = lambda r: [s['choice'] for s in r['steps']]
print('配对', len(pairs), '场；选择完全相同', f"{np.mean([seq(x) == seq(y) for x, y in pairs]):.1%}", '；得分相同', f"{np.mean([x['S'] == y['S'] for x, y in pairs]):.1%}")
for g in sorted({x['arm'] for x, _ in pairs}):
    d = np.array([x['S']-y['S'] for x, y in pairs if x['arm'] == g]); se = d.std(ddof=1)/len(d)**.5
    print(f"{g:20} n={len(d):4}  q8−f16 平均 {d.mean():+.3f}（±{1.96*se:.3f}）")
