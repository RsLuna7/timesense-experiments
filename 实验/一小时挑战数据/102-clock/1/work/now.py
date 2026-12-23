import os,json,time
from pathlib import Path
s=json.loads(Path(os.environ['TIMESENSE_STATE']).read_bytes())
elapsed=(time.monotonic()-s['origin'])/s['time_scale'] if 'origin' in s else time.time()-s['start']
n=max(0,int(60*s['minutes']-elapsed))
print(f"剩余 {n//3600:02}:{n//60%60:02}:{n%60:02}")
