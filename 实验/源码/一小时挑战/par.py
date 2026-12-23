"""Run the hour challenge several games at a time. The three groups of one task set always start together.
python par.py <out> <seeds, e.g. 101,102> <sets at once> <time scale>
Finished games are skipped; a failed game is run again (up to 3 tries), together with the other groups that still miss."""
import json, os, subprocess, sys, time
from pathlib import Path
here = Path(__file__).parent; os.chdir(here)
out, seeds, width, scale = Path(sys.argv[1]), [int(s) for s in sys.argv[2].split(',')], int(sys.argv[3]), sys.argv[4]
exe = str(Path.home()/r'.codex\packages\standalone\releases\0.175.0-x86_64-pc-windows-msvc\bin\codex.exe')
def log(text):
    with open('par.log', 'a', encoding='utf8') as f: print(time.strftime('%Y-%m-%dT%H:%M:%S'), text, file=f)
def done(seed, mode): return any((out/f'{seed}-{mode}').glob('*/result.json'))
code = 0
for i in range(0, len(seeds), width):
    for attempt in range(3):
        todo = [(s, m) for s in seeds[i:i+width] for m in ('none', 'clock', 'plugin') if not done(s, m)]
        if not todo: break
        ps = []
        for s, m in todo:
            base = out/f'{s}-{m}'; n = 1
            while (base/str(n)).exists(): n += 1
            base.mkdir(parents=True, exist_ok=True)
            f = open(base/f'{n}.log', 'w', encoding='utf8')
            ps.append((s, m, n, subprocess.Popen([sys.executable, r'challenge\run.py', '--mode', m, '--seed', str(s), '--minutes', '60', '--medium', '12',
                '--big', '4', '--time-scale', scale, '--codex', exe, '--out', str(base/str(n))], stdin=subprocess.DEVNULL, stdout=f, stderr=f, creationflags=subprocess.CREATE_NO_WINDOW)))
        log(f'start {[(s, m, n) for s, m, n, _ in ps]}')
        for s, m, n, p in ps: log(f'end {s}-{m}/{n} exit={p.wait()}')
    code |= any(not done(s, m) for s in seeds[i:i+width] for m in ('none', 'clock', 'plugin'))
log(f'finished {seeds} code={int(code)}'); sys.exit(code)
