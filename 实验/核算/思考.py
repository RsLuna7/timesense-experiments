"""实验二：思考方式 × 信息层次（用法：python 思考.py）。思考方式：关闭、不限时、不限时不计时、固定上限、按剩余时间分配。"""
from recheck import *
import os
D='../本地Qwen/实验二/'
N={'off':'关思考','free':'不限时思考','free_nocharge':'思考不计时','fixed':'固定上限','adaptive':'按剩余分配'}
R={k:load(D+k+'.jsonl') for k in N if os.path.exists(D+k+'.jsonl')}
for k in R:
    print(N[k],len(R[k]),'不一致',check(R[k]))
    for a in 'BDEF':
        X=[r for r in R[k] if r['arm']==a]; th=lambda r:sum(s['charged'] for s in r['steps'])
        print('  ',a,' '.join(f"{np.mean([r['S'] for r in X if r['ratio']==t]):.3f}" for t in (.25,.55)),f"平均 {np.mean([r['S'] for r in X]):.3f}  0分 {sum(r['score']==0 for r in X)}/{len(X)}  Token/场 {np.mean([r['tokens'] for r in X]):.0f}  思考占考试 {np.mean([th(r)/r['budget'] for r in X]):.0%}")
def cross(k1,a1,k2,a2):
    x=[dict(r,arm='x') for r in R[k1] if r['arm']==a1]+[dict(r,arm='y') for r in R[k2] if r['arm']==a2]
    q=paired(x,'x','y'); print(f"{N[k1]}+{a1} − {N[k2]}+{a2}: {q['diff']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}] p={q['p']:.4f} n={q['n']}")
cross('off','F','free','B'); cross('free','F','free','B'); cross('off','B','free','B'); cross('free_nocharge','B','off','F'); cross('off','F','fixed','F')
if 'adaptive' in R: cross('adaptive','F','fixed','F')
for k in R:
    q=paired(R[k],'E','D'); p=paired(R[k],'F','E'); print(N[k],'E-D',f"{q['diff']:+.3f} [{q['lo']:+.3f},{q['hi']:+.3f}]",' F-E',f"{p['diff']:+.3f} [{p['lo']:+.3f},{p['hi']:+.3f}]")
t=lambda k,a:np.mean([r['tokens'] for r in R[k] if r['arm']==a]); s=lambda k,a:np.mean([r['S'] for r in R[k] if r['arm']==a])
print('思考用量倍数（不限时B ÷）', {f'{N[k]}+F':(round(t('free','B')/t(k,'F'),1),round(s(k,'F')-s('free','B'),3)) for k in R})
