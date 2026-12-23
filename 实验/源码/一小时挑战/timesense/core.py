import time

def clock(seconds):
    h, rem = divmod(max(0, int(seconds)), 3600)
    return f"{h:02}:{rem//60:02}:{rem%60:02}"

def render(minutes, start, tasks, factor=1., now=None, machine=None):
    remaining = minutes*60 + start - (time.time() if now is None else now)
    if factor <= 0:
        raise ValueError("factor")
    lines = ["剩余 " + clock(remaining)]
    for t in tasks:
        if t['status'] == 'done':
            continue
        estimate = t.get('remaining', t['minutes'])
        label = ''
        duration = t.get('machine',0)
        if duration:
            info = machine or {}
            if t['id'] in info.get('ready',[]):
                label = '结果已出 '
            else:
                estimate += info.get('left',0)
                if info.get('running') == t['id']:
                    label = '运行中 '
                else:
                    estimate += duration
        flag = '来得及' if remaining >= estimate*60*factor else '来不及'
        lines.append(f"{t['id']} {t['title']} {label}{estimate:.4g}分 {flag}")
    return '\n'.join(lines)
