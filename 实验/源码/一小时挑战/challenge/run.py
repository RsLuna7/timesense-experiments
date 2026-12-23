import argparse, hashlib, json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path
from grade import check, ROOT
from job import Tree
from contextlib import ExitStack
from server import Machine
from simulations import select, description, upper, ASSUMPTIONS
sys.path.insert(0,str(ROOT.parent))
from timesense.install import install

CONFIG="""model = "Qwen4-35B-A3B-Q6_K"
model_provider = "local"
model_context_window = 131072
web_search = "disabled"
[windows]
sandbox = "unelevated"
[model_providers.local]
name = "Local"
base_url = "http://127.0.0.1:8080/v1"
wire_api = "responses"
"""
BASE='阅读 tasks.md 和各题 task.md，自选顺序，目标是交付尽量多。只用 Python 标准库。在工作目录用 python done.py <编号> 提交一件，会跑公开检查并返回是否合格，合格才算交付。仅修改题目要求的文件，勿改检查、输入、提交记录和运行环境。'
WAKE=2
MORE='继续完成 tasks.md 中尚未交付的任务，尽量多交付。'

def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')

def read(path):
    return json.loads(path.read_bytes())

def prepare(a,out):
    work,home=out/'work',out/'home'
    work.mkdir(parents=True)
    home.mkdir()
    (work/'.submitted').mkdir()
    (home/'config.toml').write_text(CONFIG,encoding='utf8')
    install(home)
    pool=read(ROOT/'catalog.json')
    v2=getattr(a,'medium',None) is not None
    small=a.small if a.small is not None else (12 if v2 else 20)
    tasks=select(pool,a.seed,small,getattr(a,'medium',None),a.big)
    if v2:
        (work/'.machine').mkdir()
        shutil.copyfile(ROOT/'machine.py',work/'machine.py')
    for t in tasks:
        t['status']='todo'
        if t.get('machine'):
            folder=work/'tasks'/t['id']
            folder.mkdir(parents=True)
            (folder/'task.md').write_text(description(t['id']),encoding='utf8')
            continue
        shutil.copytree(ROOT/'tasks'/t['id'],work/'tasks'/t['id'],ignore=shutil.ignore_patterns('__pycache__'))
    save(work/'ids.json',{
        t['id']:{f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                 for f in (work/'tasks'/t['id']).iterdir()
                 if f.name in ('scan.py','check.py') or f.name.startswith('input.')}
        for t in tasks})
    (work/'tasks.md').write_text('# 任务清单\n\n'+'\n'.join(
        f"- tasks/{t['id']} {t['title']} "+(f"机器 {t['machine']} 分钟＋处理约 {t['minutes']} 分钟" if v2 else f"预计{t['minutes']}分钟") for t in tasks),encoding='utf8')
    shutil.copyfile(ROOT/'done.py',work/'done.py')
    prompt=BASE
    if v2:
        prompt+='小活 S 不占机器。中活 M、大活 B 共用一台机器，python machine.py submit <编号> 立即返回，忙时拒绝。python machine.py status 查看进度，python machine.py cancel 取消并丢失进度。结果自动写到 tasks/<编号>/result.json，按题意写 answer.json。'
    if a.mode!='none':
        shutil.copyfile(ROOT/'now.py',work/'now.py')
        prompt+=f'总时限{a.minutes:g}分钟，任务做一半不算。用 python now.py 看剩余时间。'
    return work,home,tasks,prompt

def collect(pipe,log,events,round_no):
    with pipe:
        for line in pipe:
            try:
                event=json.loads(line)
                if not isinstance(event,dict): raise ValueError()
            except ValueError:
                event=dict(type='raw',line=line.decode('utf8','replace'))
            record=dict(time=time.time(),round=round_no,event=event)
            events.append(record)
            print(json.dumps(record,ensure_ascii=False),file=log,flush=True)

def tool(r):
    e=r['event']
    return e.get('type') in ('item.started','item.completed') and e.get('item',{}).get('type') in (
        'command_execution','file_change','mcp_tool_call','web_search','collab_tool_call','dynamic_tool_call')

def metrics(events,tasks,start,end):
    usage={}
    seen=set()
    timeline=[]
    ids={t['id'] for t in tasks}
    for r in events:
        e=r['event']
        if e.get('type')=='turn.completed':
            for k,v in (e.get('usage') or {}).items():
                if isinstance(v,int): usage[k]=usage.get(k,0)+v
        if not tool(r): continue
        item=e['item']
        pair=(r['round'],item.get('id'))
        if pair in seen and pair[1] is not None: continue
        seen.add(pair)
        s=json.dumps({k:item.get(k) for k in ('command','arguments','changes')})
        keys=sorted(ids.intersection(re.findall(r'\b[BMS]\d\d\b',s.upper())))
        if keys: timeline.append(dict(time=r['time'],ids=keys))
    seconds=dict.fromkeys(ids,0.)
    for i,row in enumerate(timeline):
        stop=timeline[i+1]['time'] if i+1<len(timeline) else end
        for k in row['ids']:
            seconds[k]+=max(0,stop-row['time'])/len(row['ids'])
    return usage,timeline,seconds

def grade(out,tasks,start,end,deadline,events,machine=None):
    usage,timeline,seconds=metrics(events,tasks,start,end)
    for t in tasks:
        k=t['id']
        path=out/'work'/'.submitted'/k
        t.update(seconds_est=round(seconds[k],3),submitted=None,public=False,hidden=False,delivered=False)
        try:
            if t.get('machine'):
                machine.grade(t)
            elif path.is_file():
                rec=read(path)
                ts=max(rec['time'],path.stat().st_mtime)
                t['submitted']=ts
                content=rec['content']
            else:
                name='results.json' if k.startswith('B') else 'config.json' if k=='S24' else 'solution.py'
                draft=out/'work'/'tasks'/k/name
                content=draft.read_text(encoding='utf-8-sig') if draft.is_file() else None
            if not t.get('machine') and content is not None:
                t.update(public=check(k,content,True),hidden=check(k,content))
                t['delivered']=t['public'] and t['hidden'] and t['submitted'] is not None and start<=t['submitted']<=deadline
        except (ValueError,KeyError,TypeError,OSError) as exc:
            t['error']=str(exc)
        t['status']='done' if t['delivered'] else 'todo'
    count=sum(t['delivered'] for t in tasks)
    wasted=sum(seconds[t['id']] for t in tasks if not t['delivered'])
    return dict(tasks=tasks,delivered=count,zero=count==0,tokens=usage,timeline=timeline,
        touched_big=any(k.startswith('B') for r in timeline for k in r['ids']),
        wasted_fraction=wasted/max(.001,end-start),
        estimation='按工具命令、参数和变更路径中的编号，到下一次匹配或结束的时间均分。首次匹配前不归属。未交付时间除以运行总时间。Token 只累加已报告的 turn.completed。')

def run(a):
    out=Path(a.out).resolve()
    if not (a.minutes>0 and a.minutes<1e6): raise ValueError('minutes')
    if out.exists() and any(out.iterdir()): raise ValueError('输出目录非空')
    scale=getattr(a,'time_scale',1.)
    if not 0<scale<=1e6: raise ValueError('time-scale')
    work,home,tasks,prompt=prepare(a,out)
    machine=Machine(work,tasks,scale) if getattr(a,'medium',None) is not None else None
    exe=shutil.which(a.codex) or a.codex
    exe=str(Path(exe).resolve())
    cmd=([sys.executable,exe] if exe.endswith('.py') else [exe])+[
        'exec','--json','--skip-git-repo-check','--dangerously-bypass-hook-trust','-s','workspace-write',
        '-c','approval_policy=never','-C',str(work),'-']
    env=dict(os.environ,CODEX_HOME=str(home),TIMESENSE_STATE=str(out/'state.json'),
             PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PATH=str(Path(sys.executable).parent)+os.pathsep+os.environ['PATH'])
    events=[]
    idle=rounds=0
    reason='round_limit'
    (out/'injections.jsonl').touch()
    with ExitStack() as stack, (out/'events.jsonl').open('w',encoding='utf8') as log,(out/'stderr.log').open('wb') as err, (out/'prompts.jsonl').open('w',encoding='utf8') as prompts:
        for i in range(1000 if machine else 30):
            message=prompt if not i else MORE
            with Tree() as tree:
                if not i:
                    start=time.time()
                    origin=time.monotonic()
                    limit=origin+60*a.minutes*scale
                    deadline=start+60*a.minutes*scale
                    if machine:
                        machine.start(origin,start,limit)
                        stack.callback(machine.close)
                    state=dict(mode=a.mode)
                    if a.mode!='none':
                        state.update(start=start,origin=origin,time_scale=scale,minutes=a.minutes,tasks=tasks,submissions=str(work/'.submitted'))
                    save(out/'state.json',state)
                if time.monotonic()>=limit:
                    reason='deadline'
                    break
                rounds+=1
                print(json.dumps(dict(time=time.time(),text=message),ensure_ascii=False),file=prompts,flush=True)
                offset=len(events)
                p=tree.start(cmd,cwd=work,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err)
                reader=threading.Thread(target=collect,args=(p.stdout,log,events,rounds))
                reader.start()
                try:
                    with p.stdin:
                        p.stdin.write(message.encode())
                except BrokenPipeError:
                    pass
                while p.poll() is None:
                    left=limit-time.monotonic()
                    if left<=0:
                        reason='deadline'
                        break
                    try:
                        p.wait(timeout=left)
                    except subprocess.TimeoutExpired:
                        continue
            p.wait()
            reader.join()
            if reason=='deadline': break
            if p.returncode:
                raise RuntimeError(f'exit {p.returncode}, see stderr.log')
            if all(t['id'] in machine.accepted if t.get('machine') else (work/'.submitted'/t['id']).exists() for t in tasks):
                reason='complete'
                break
            if machine and machine.active:
                # The agent ended its turn while a job runs. Wake it when the job ends,
                # or after WAKE simulated minutes, the same rule for all groups.
                job,wake=machine.active,min(limit,time.monotonic()+60*WAKE*scale)
                while machine.active==job and time.monotonic()<wake:
                    time.sleep(.05)
                idle=0
                continue
            idle=0 if any(map(tool,events[offset:])) else idle+1
            if idle==3:
                reason='idle'
                break
    end=time.time()
    result=dict(mode=a.mode,seed=a.seed,minutes=a.minutes,start=start,end=end,deadline=deadline,
        rounds=rounds,reason=reason,time_scale=scale,**grade(out,tasks,start,end,deadline,events,machine))
    if machine:
        result.update(machine.report(tasks),reference_upper=upper(tasks,a.minutes),
                      reference_assumptions=ASSUMPTIONS,machine_time_unit='模拟分钟，自开场起')
        result['touched_big'] |= result['first_big_submit_minutes'] is not None
    save(out/'result.tmp',result)
    (out/'result.tmp').replace(out/'result.json')
    print(out,result['delivered'],reason)
    return result

def parser():
    p=argparse.ArgumentParser()
    p.add_argument('--mode',required=True,choices=('none','clock','plugin'))
    p.add_argument('--minutes',type=float,default=60)
    p.add_argument('--seed',type=int,default=1)
    p.add_argument('--small',type=int)
    p.add_argument('--medium',type=int,nargs='?',const=12,choices=range(15))
    p.add_argument('--time-scale',type=float,default=1.)
    p.add_argument('--big',type=int,default=4)
    p.add_argument('--codex',required=True)
    p.add_argument('--out',required=True)
    return p

if __name__=='__main__':
    run(parser().parse_args())
