import argparse, json, shutil, sys
from pathlib import Path

def install(home, preview=False, remove=False):
    home = Path(home).resolve()
    target, folder = home/'hooks.json', home/'timesense'
    cmd = folder/'hook.cmd'
    backup = folder/'original'
    if remove:
        if not (folder/'installed').exists():
            raise ValueError('TimeSense 未安装')
        if preview:
            return '恢复原 hooks.json' if backup.exists() else '移除 hooks.json'
        if backup.exists():
            backup.replace(target)
        else:
            target.unlink(missing_ok=True)
        shutil.rmtree(folder)
        return '已卸载'
    if folder.exists() or any(c.isspace() or c in '"&|<>^%()' for c in str(cmd)):
        raise ValueError('请使用无空格、无特殊字符、未装 TimeSense 的目录')
    config = json.loads(target.read_bytes()) if target.exists() else {}
    for event in ('PostToolUse','UserPromptSubmit'):
        config.setdefault('hooks',{}).setdefault(event,[]).append(
            dict(hooks=[dict(type='command',command=str(cmd),commandWindows=str(cmd),timeout=20)]))
    data = json.dumps(config,ensure_ascii=False,indent=2)
    if not preview:
        folder.mkdir(parents=True)
        if target.exists():
            shutil.copyfile(target,backup)
        for name in ('core.py','hook.py','hook.cmd'):
            src = Path(__file__).with_name(name)
            if name.endswith('cmd'):
                (folder/name).write_text(src.read_text().replace(r'%~dp0..\tools\python\python.exe',sys.executable),encoding='utf8')
            else:
                shutil.copyfile(src,folder/name)
        (folder/'installed').touch()
        tmp = folder/'new'
        tmp.write_text(data,encoding='utf8')
        tmp.replace(target)
    return data

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('home')
    p.add_argument('--preview',action='store_true')
    p.add_argument('--uninstall',action='store_true')
    a = p.parse_args()
    print(install(a.home,a.preview,a.uninstall))
