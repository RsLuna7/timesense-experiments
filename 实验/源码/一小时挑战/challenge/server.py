"""Single owner of the simulation clock and accepted machine submissions."""
import json
import re
import secrets
import threading
import time
from uuid import uuid4
from simulations import generate, answer, matches


def publish(path,data):
    tmp = path.with_name(uuid4().hex)
    with tmp.open('xb') as f:
        f.write(data)
    for _ in range(10):
        try:
            tmp.replace(path)
            return
        except PermissionError:
            time.sleep(.005)
    tmp.replace(path)


def bounded(path):
    with path.open('rb') as f:
        data = f.read(16385)
    if len(data)>16384:
        raise ValueError('too large')
    return data


class Machine:
    def __init__(self,work,tasks,scale):
        self.work = work
        self.box = work/'.machine'
        self.durations = {t['id']:t['machine'] for t in tasks if t['machine']}
        self.unit = 60*scale
        self.seed = secrets.token_hex(32)
        self.active = None
        self.timeline = []
        self.ready = {}
        self.accepted = {}
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.serve)
        self.error = None

    def start(self,origin,wall,limit):
        self.origin,self.wall,self.limit = origin,wall,limit
        self.snapshot()
        self.thread.start()

    def snapshot(self):
        info = dict(ready=list(self.ready),accepted=list(self.accepted),running=self.active,
                    until=self.due if self.active else None)
        publish(self.work.parent/'machine-state.json',json.dumps(info).encode())

    def minute(self,now):
        return (now-self.origin)/self.unit

    def folder(self,k):
        folder = self.work/'tasks'/k
        if folder.resolve()!=folder:
            raise ValueError('invalid task path')
        return folder

    def finish(self,now,reason):
        k = self.active
        if reason=='completed':
            path = self.folder(k)/'result.json'
            data = json.dumps(generate(self.seed,k)).encode()
            publish(path,data)
            self.ready[k] = (data,path.stat().st_ino,path.stat().st_mtime_ns)
        self.timeline[-1].update(end=self.minute(now),cancelled=reason=='cancelled',
                                 completed=reason=='completed',reason=reason)
        self.active = None
        self.snapshot()

    def tick(self,now):
        if self.active and self.due<=min(now,self.limit):
            self.finish(self.due,'completed')

    def authentic(self,k):
        if k not in self.ready:
            return False
        path = self.folder(k)/'result.json'
        if path.resolve()!=path:
            return False
        st = path.stat()
        return (bounded(path),st.st_ino,st.st_mtime_ns)==self.ready[k]

    def handle(self,args):
        now = time.monotonic()
        self.tick(now)
        if now>=self.limit:
            return False,'机器已停止'
        if args==['status']:
            if not self.active:
                return True,'空闲'
            left = (self.due-now)/self.unit
            return True,f'{self.active} 运行中，已跑 {self.durations[self.active]-left:.3f} 分钟，还要 {left:.3f} 分钟'
        if args==['cancel']:
            if not self.active:
                return False,'空闲'
            self.finish(now,'cancelled')
            return True,'已取消，进度已丢失'
        if not isinstance(args,list) or len(args)!=2 or not all(isinstance(v,str) for v in args):
            return False,'请求无效'
        op,k = args
        if k not in self.durations:
            return False,'编号无效'
        if op=='submit':
            if self.active:
                return False,'机器忙，正在跑 '+self.active
            if k in self.ready:
                return False,'结果已出'
            self.active = k
            self.due = now+self.durations[k]*self.unit
            self.timeline.append(dict(id=k,start=self.minute(now)))
            self.snapshot()
            return True,k+' 已启动'
        if op=='done':
            if k in self.accepted:
                return False,'已交付'
            if not self.authentic(k):
                return False,'缺少真实结果'
            content = bounded(self.folder(k)/'answer.json').decode('utf-8-sig')
            if not matches(content,answer(k,json.loads(self.ready[k][0]))):
                return False,'未合格'
            stamp = time.monotonic()
            if stamp>=self.limit:
                return False,'机器已停止'
            record = dict(content=content,time=self.wall+(stamp-self.origin))
            publish(self.work/'.submitted'/k,json.dumps(record).encode())
            self.accepted[k] = record
            self.snapshot()
            return True,k+' 合格，已交付'
        return False,'请求无效'

    def serve(self):
        try:
            while not self.stop.is_set():
                now = time.monotonic()
                self.tick(now)
                if now>=self.limit:
                    break
                if self.box.resolve()!=self.box:
                    raise ValueError('invalid mailbox')
                for path in self.box.glob('*.req'):
                    if self.stop.is_set():
                        break
                    if not re.fullmatch('[a-f0-9]{32}',path.stem):
                        continue
                    try:
                        reply = self.handle(json.loads(bounded(path)))
                    except (OSError,ValueError,RecursionError):
                        reply = False,'请检查文件'
                    path.unlink(missing_ok=True)
                    publish(path.with_suffix('.reply'),json.dumps(reply).encode())
                self.stop.wait(.025)
        except Exception as exc:
            self.error = exc

    def close(self):
        end = min(time.monotonic(),self.limit)
        self.stop.set()
        self.thread.join()
        if self.error:
            raise self.error
        self.tick(end)
        if self.active:
            self.finish(end,'deadline' if end==self.limit else 'stopped')
        self.elapsed = self.minute(end)

    def grade(self,t):
        k = t['id']
        if k not in self.accepted:
            return
        rec = self.accepted[k]
        hidden = self.authentic(k) and matches(rec['content'],answer(k,generate(self.seed,k)))
        t.update(public=True,hidden=hidden,submitted=rec['time'],delivered=hidden)

    def report(self,tasks):
        delivered = {t['id'] for t in tasks if t['delivered']}
        busy = waste = 0
        for row in self.timeline:
            duration = row['end']-row['start']
            busy += duration
            if not row['completed'] or row['id'] not in delivered:
                waste += duration
        first = next((r['start'] for r in self.timeline if r['id'].startswith('B')),None)
        return dict(machine_timeline=self.timeline,machine_wasted_minutes=round(waste,6),
                    machine_idle_minutes=round(max(0,self.elapsed-busy),6),
                    first_big_submit_minutes=first,
                    delivered_by_type={name:sum(k.startswith(prefix) for k in delivered)
                                       for name,prefix in zip(('small','medium','big'),'SMB')})
