import json, os, sys, time
from pathlib import Path

def main():
    path = Path(os.environ['TIMESENSE_STATE'])
    state = json.loads(path.read_bytes())
    if state['mode'] in ('clock','none'):
        return
    if state['mode'] != 'plugin':
        raise ValueError('mode')
    event = json.load(sys.stdin.buffer)['hook_event_name']
    if event not in ('PostToolUse','UserPromptSubmit'):
        return
    from core import render
    if 'submissions' in state:
        for t in state['tasks']:
            if not t.get('machine') and (Path(state['submissions'])/t['id']).is_file():
                t['status']='done'
    now = time.time()
    info = {}
    snapshot = path.with_name('machine-state.json')
    if snapshot.exists():
        info = json.loads(snapshot.read_bytes())
        for t in state['tasks']:
            if t['id'] in info.get('accepted',[]):
                t['status']='done'
    mono = time.monotonic()
    scale = state.get('time_scale',1)
    if info.get('running'):
        info['left'] = max(0,info['until']-mono)/(60*scale)
    elapsed = (mono-state['origin'])/scale if 'origin' in state else now-state['start']
    msg = render(state['minutes'],0,state['tasks'],state.get('factor',1),elapsed,info)
    with path.with_name('injections.jsonl').open('a',encoding='utf8') as f:
        print(json.dumps(dict(time=now,event=event,text=msg),ensure_ascii=False),file=f)
    data = dict(hookSpecificOutput=dict(hookEventName=event,additionalContext=msg))
    sys.stdout.buffer.write(json.dumps(data,ensure_ascii=False).encode())
    sys.stdout.buffer.flush()

if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        try:
            dest = Path(os.environ.get('TIMESENSE_STATE',__file__)).with_name('hook_errors.log')
            with dest.open('a',encoding='utf8') as f:
                print(time.time(),repr(exc),file=f)
        except BaseException:
            pass
        os._exit(0)
