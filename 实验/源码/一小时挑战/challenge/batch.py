import argparse
from run import run,read,Path
p=argparse.ArgumentParser()
p.add_argument('manifest')
p.add_argument('--out',required=True,type=Path)
p.add_argument('--codex',required=True)
p.add_argument('--medium',type=int,nargs='?',const=12)
p.add_argument('--time-scale',type=float,default=1.)
a=p.parse_args()
rows=read(Path(a.manifest))
if a.medium is not None:
    groups={}
    for mode,seed,minutes in rows:
        groups.setdefault((seed,minutes),[]).append(mode)
    rows=[]
    modes=['none','clock','plugin']
    for (seed,minutes),selected in groups.items():
        shift=(seed-1)%3
        order=modes[shift:]+modes[:shift]
        rows.extend((m,seed,minutes) for m in sorted(selected,key=order.index))
for i,(mode,seed,minutes) in enumerate(rows):
    assert mode in ('none','plugin','clock')
    base=a.out/f'{i:03}-{mode}-{seed}-{minutes}'
    if a.medium is not None:
        base=base.with_name(base.name+f'-m{a.medium}-x{a.time_scale}')
    if any(base.glob('*/result.json')):
        continue
    n=1
    while (base/str(n)).exists(): n+=1
    run(argparse.Namespace(mode=mode,seed=seed,minutes=minutes,out=base/str(n),codex=a.codex,small=None,big=4,medium=a.medium,time_scale=a.time_scale))
