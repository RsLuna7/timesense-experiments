import json,sys,uuid,shutil,subprocess
from contextlib import contextmanager
from pathlib import Path
from job import Tree
ROOT=Path(__file__).resolve().parent

@contextmanager
def scratch():
    d=ROOT.parent/('.grade-'+uuid.uuid4().hex)
    d.mkdir()
    try:
        yield d
    finally:
        shutil.rmtree(d)

def check(key,content,public=False,scaled=False,generate=False,corrupt=False):
    base=ROOT/('tasks' if public else 'hidden')/key
    big=key.startswith('B')
    with scratch() as tmp:
        d=Path(tmp)
        for f in base.iterdir():
            if f.name=='check.py' or f.name=='scan.py' or f.name.startswith('input.'):
                shutil.copyfile(f,d/f.name)
        if big and scaled:
            inp=d/'input.json'
            inp.write_text(json.dumps(dict(json.loads(inp.read_bytes()),groups=4,steps=3000)))
        name='config.json' if key=='S24' else 'results.json' if big and not generate else 'solution.py'
        if content is not None:
            (d/name).write_text(content,encoding='utf8')
        def execute(script):
            with Tree() as tree:
                p=tree.start([sys.executable,'-E','-B',script],cwd=d,stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL)
                try:
                    return p.wait(timeout=36000 if big and not scaled else 10)==0
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
                    return False
        if generate:
            assert execute('solution.py')
        if corrupt:
            path=d/'results.json'
            obj=json.loads(path.read_bytes())
            obj['3'][1]+=1
            path.write_text(json.dumps(obj))
        return execute('check.py')
