import hashlib, json, shutil, subprocess, sys, time, uuid
from pathlib import Path

root=Path(__file__).resolve().parent
key=sys.argv[1]
ids=json.loads((root/'ids.json').read_bytes())
if key not in ids:
    sys.exit('编号无效')
if (root/'.machine').is_dir() and key[0] in 'MB':
    from machine import request
    request('done',key)
    sys.exit()
folder=root/'tasks'/key
name='results.json' if key.startswith('B') else 'config.json' if key=='S24' else 'solution.py'
dest=root/'.submitted'/key
if dest.exists():
    sys.exit('已交付')
# Plain mkdir: tempfile restricts the folder ACL to the owner, which the Codex sandbox user is not.
tmp=root/f'.check-{uuid.uuid4().hex}'
tmp.mkdir()
try:
    for f,digest in ids[key].items():
        buf=(folder/f).read_bytes()
        if hashlib.sha256(buf).hexdigest()!=digest:
            sys.exit('请恢复原始输入和检查文件')
        (tmp/f).write_bytes(buf)
    if not (folder/name).is_file():
        sys.exit('缺少交付文件')
    content=(folder/name).read_text(encoding='utf-8-sig')
    (tmp/name).write_text(content,encoding='utf8')
    if subprocess.call([sys.executable,'-B','-E','check.py'],cwd=tmp):
        sys.exit('未合格')
    record=dict(time=time.time(),content=content)
    pending=tmp/'pending'
    pending.write_text(json.dumps(record),encoding='utf8')
    pending.rename(dest)
finally:
    shutil.rmtree(tmp,ignore_errors=True)
print(key,'合格，已交付')
