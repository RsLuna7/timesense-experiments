"""一键重算：解压逐场记录 → 独立重放每一场 → 重算论文里的数字和图 → 与随包附上的结果逐行比对。
用法：python 重算.py          全部
      python 重算.py 机床 挑战   只跑名字里含这些字的步骤"""
import lzma, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent; H = R/'实验/核算'; WANT = R/'预期输出'
Q = '../本地Qwen/'; M = Q+'实验三机床/'; I = Q+'实验四待办/'; C = Q+'对照组/'
STEPS = {
 '实验一_问法一': ('qwen1.py', Q+'实验一/w0a.jsonl', Q+'实验一/w0b.jsonl'), '实验一_问法二': ('qwen1.py', Q+'实验一/w1.jsonl'),
 '实验一_问法三': ('qwen1.py', Q+'实验一/w2.jsonl'), '实验一_三种问法对比': ('措辞.py',),
 'R组_问法一': ('对照.py', '0', C+'relist_w0f.jsonl'), 'R组_问法二': ('对照.py', '1', C+'relist_w1.jsonl'), 'R组_问法三': ('对照.py', '2', C+'relist_w2.jsonl'),
 'R组_缓存精度': ('精度.py', C+'relist_w0_q8不计入.jsonl', C+'relist_w0f.jsonl'),
 '实验二_思考': ('思考.py',), 'DeepSeek': ('ds.py',),
 '机床_10件': ('场景.py', '--show', M+'machine0_10.jsonl'), '机床_15件': ('场景.py', '--show', M+'machine0_15.jsonl'), '机床_误差50': ('场景.py', '--show', M+'machine50.jsonl'),
 '待办_核对': ('场景.py', '--show', I+'inbox0f.jsonl'), '待办_误差50核对': ('场景.py', '--show', I+'inbox50.jsonl'),
 '待办_主要比较': ('待办.py', I+'inbox0f.jsonl'), '待办_误差50比较': ('待办.py', I+'inbox50.jsonl'), '挑战': ('挑战.py',),
 '论文图表': (str(R/'论文/正文/图/画图.py'),)}

def unpack():
    n = 0
    for x in R.rglob('*.jsonl.xz'):
        f = x.with_suffix('')
        if f.exists(): continue
        t = f.with_suffix('.part')
        with lzma.open(x) as a, open(t, 'wb') as b: shutil.copyfileobj(a, b, 1 << 20)
        t.replace(f); n += 1
    print(f'解压 {n} 个文件')

def run(item):
    name, args = item; t = time.time()
    p = subprocess.run([sys.executable, '-B', '-X', 'utf8', *args], cwd=H, capture_output=True, text=True, encoding='utf8', env=dict(os.environ, PYTHONUTF8='1'))
    out = p.stdout.replace('\r\n', '\n')
    (R/'重算输出').mkdir(exist_ok=True); (R/'重算输出'/f'{name}.txt').write_text(out+p.stderr, encoding='utf8')
    if p.returncode: return name, '运行出错：'+(p.stderr.strip().splitlines() or ['?'])[-1], time.time()-t
    if any(m not in ('{}', '0') for m in re.findall(r'不一致 (\{.*?\}|\d+)', out)): return name, '重放发现不一致，见 重算输出', time.time()-t
    f = WANT/f'{name}.txt'
    if '--保存' in sys.argv: WANT.mkdir(exist_ok=True); f.write_text(out, encoding='utf8'); return name, '已保存', time.time()-t
    a, b = out.split('\n'), f.read_text(encoding='utf8').split('\n'); d = [i for i in range(max(len(a), len(b))) if a[i:i+1] != b[i:i+1]]
    return name, '一致' if not d else f'有 {len(d)} 行不同，第一处在第 {d[0]+1} 行', time.time()-t

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); pick = [a for a in sys.argv[1:] if a[0] != '-']; T = time.time(); unpack()
    todo = [(k, v) for k, v in STEPS.items() if not pick or any(w in k for w in pick)]; bad = 0
    with ThreadPoolExecutor(2) as ex:
        for n, r, t in ex.map(run, todo): bad += r not in ('一致', '已保存'); print(f'{n:12}\t{r}\t{t:.0f} 秒', flush=True)
    print(f'\n共 {len(todo)} 步，{"全部与附带结果一致" if not bad else str(bad)+" 步需要查看"}，用时 {time.time()-T:.0f} 秒'); sys.exit(bool(bad))
