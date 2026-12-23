import json,os,subprocess,sys,time
from pathlib import Path
wd=Path.cwd()
home=Path(os.environ['CODEX_HOME'])
out=home.parent
assert sys.argv[1:]==['exec','--json','--skip-git-repo-check','--dangerously-bypass-hook-trust','-s','workspace-write','-c','approval_policy=never','-C',str(wd),'-']
prompt=sys.stdin.buffer.read().decode()
def hook(event):
    cmd=json.loads((home/'hooks.json').read_bytes())['hooks'][event][0]['hooks'][0]['commandWindows']
    reply=subprocess.check_output([cmd],input=json.dumps(dict(hook_event_name=event)).encode())
    if reply: assert json.loads(reply)['hookSpecificOutput']['hookEventName']==event
def emit(**data):
    print(json.dumps(data),flush=True)
def tool(cmd):
    emit(type='item.started',item=dict(type='command_execution',command=cmd,id=cmd))
    hook('PostToolUse')
hook('UserPromptSubmit')
if os.getenv('FAKE_IDLE'):
    sys.exit()
if not (out/'pid').exists():
    (out/'pid').write_text(str(os.getpid()))
    tool('read tasks/B01/task.md')
    tool('edit tasks/S01/solution.py')
    (wd/'tasks/S01/solution.py').write_text('import math\ndef solve(data):return int(1000*data[0]/(math.pi*data[1]))')
    subprocess.check_call(['python','done.py','S01'],stdout=subprocess.DEVNULL)
    tool('python done.py S01')
    if (wd/'tasks/S03').exists():
        (wd/'tasks/S03/solution.py').write_text('def solve(data): return 11')
        subprocess.check_call(['python','done.py','S03'],stdout=subprocess.DEVNULL)
        tool('python done.py S03')
    if (wd/'now.py').exists():
        assert '剩余' in subprocess.check_output(['python','now.py']).decode()
    emit(type='turn.completed',usage=dict(input_tokens=10,output_tokens=4))
else:
    assert '继续' in prompt
    p=subprocess.Popen([sys.executable,'-c','import time,subprocess,sys;time.sleep(25);subprocess.call([sys.executable,"done.py","S02"])'])
    (out/'child').write_text(str(p.pid))
    (out/'parent').write_text(str(os.getpid()))
    (wd/'tasks/S02/solution.py').write_text('def solve(data): return sum(data[0]<=v<=data[1] for v in data[2])')
    time.sleep(60)
