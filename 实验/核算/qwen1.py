from recheck import *
import sys
R=load(*sys.argv[1:]); print(len(R),'不一致',check(R))
show(R,[('F','E'),('D','B'),('B','A'),('E','D'),('C','B'),('G','F'),('F','B')])
print('\n探针: 组 剩余时间答对 来得及答对 解析失败 | 答对来得及时仍选错')
for a in 'BCDEFG':
    st=[s for r in R if r['arm']==a for s in r['steps'] if s.get('probes')]
    if not st: continue
    ok=[s for s in st if s['kind']=='work' and s['any_feasible']]
    c=[s for s in ok if s['probes'][1]['correct']]; w=[s for s in ok if not s['probes'][1]['correct']]
    f=lambda L:round(np.mean([not s['feasible'] for s in L]),3) if L else None
    print(a,*[round(np.mean([s['probes'][j]['correct'] for s in st]),3) for j in(0,1)],round(np.mean([s['probes'][1]['parse_failed'] for s in st]),3),'|',f(c),len(c),'答错时',f(w),len(w))
