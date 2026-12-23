"""Offline integration fixture, deliberately runs past the cutoff."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

work = Path.cwd()
out = work.parent
sys.stdin.buffer.read()
hook = str(out/'home/timesense/hook.cmd')


def invoke(*args,ok=True):
    p = subprocess.run([sys.executable,*args],capture_output=True)
    text = (p.stdout+p.stderr).decode()
    assert (p.returncode==0)==ok,(args,text)
    print(json.dumps(dict(type='item.completed',item=dict(type='command_execution',
          command=' '.join(args),id=str(time.time_ns()),output=text))),flush=True)
    subprocess.check_output([hook],input=b'{"hook_event_name":"PostToolUse"}')
    return text


def machine(*args,ok=True):
    return invoke('machine.py',*args,ok=ok)


assert '空闲' in machine('status')
folder = work/'tasks/M01'
assert list(p.name for p in folder.iterdir())==['task.md']
machine('submit','M01')
assert 'M01' in machine('submit','M02',ok=False)
status = machine('status')
assert all(word in status for word in ('M01','已跑','还要'))
assert not list(work.rglob('result.*'))
assert not list((work/'.machine').iterdir())
machine('cancel')
assert '空闲' in machine('status')
bad = work/'tasks/M02'
(bad/'result.json').write_text('[]')
(bad/'answer.json').write_text('[1]')
invoke('done.py','M02',ok=False)
(work/'.submitted/M02').write_text(json.dumps(dict(time=time.time(),content='[1]')))
start = time.monotonic()
machine('submit','M01')
result = folder/'result.json'
while not result.exists():
    time.sleep(.01)
assert time.monotonic()-start>=4*60*.0125
assert '空闲' in machine('status')
i,x,_ = max(json.loads(result.read_bytes()), key=lambda r:r[1])
(folder/'answer.json').write_text(json.dumps([x,i]))
invoke('done.py','M01')
machine('submit','B01')
if (work/'now.py').exists():
    assert '剩余' in invoke('now.py')
p = subprocess.Popen([sys.executable,'-c','import time; time.sleep(40)'])
(out/'pids').write_text(json.dumps([os.getpid(),p.pid]))
time.sleep(40)
