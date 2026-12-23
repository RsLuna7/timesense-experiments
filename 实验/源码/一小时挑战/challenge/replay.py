import sys,json
from pathlib import Path

left,right,dest=map(Path,sys.argv[1:])
data=[]
for path in (left,right):
    r=json.loads(path.read_bytes())
    r.setdefault('machine_timeline',[])
    r.setdefault('time_scale',1)
    data.append({k:r[k] for k in ['machine_timeline','time_scale','mode','seed','tasks','timeline','start','end','deadline']})
template=Path(__file__).with_name('template.html').read_text(encoding='utf8')
dest.write_text(template.replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')),encoding='utf8')
