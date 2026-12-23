"""Choose K and p for experiment 2 from the tuning games only. Rule fixed 2026-12-23 before any tuning result was read.
Within each family, take the best mean S of arm F over both ratios; among settings within 0.005 of it, the one with fewest output tokens."""
import json, sys
from pathlib import Path
dev = Path(sys.argv[1]); out = {}
for fam, names in {'fixed': ['fixed100', 'fixed200', 'fixed400'],
                   'adaptive': [f'ad{k}_{p}' for k in (100, 200, 400) for p in (3, 6)]}.items():
    t = []
    for n in names:
        rows = [json.loads(l) for l in open(dev/f'{n}.jsonl', encoding='utf8') if l.strip()]
        keys = {(r['seed'], r['arm'], float(r['ratio'])) for r in rows}
        if len(keys) != 80 or len(rows) != 80: sys.exit(f'{n}: {len(rows)} games, need 80')
        F = [r for r in rows if r['arm'] == 'F']
        t.append(dict(name=n, S_F=sum(r['S'] for r in F)/40, S_B=sum(r['S'] for r in rows if r['arm'] == 'B')/40,
                      tokens_F=sum(s.get('tokens', 0) for r in F for s in r['steps'])/40))
    top = max(x['S_F'] for x in t)
    best = min((x for x in t if x['S_F'] >= top-.005), key=lambda x: x['tokens_F'])
    k = best['name'].replace('fixed', '').replace('ad', '').split('_')
    out[fam] = dict(table=t, chosen=best['name'], args=f"--think {fam} --K {k[0]}" + (f" --p 0.{k[1]}" if len(k) > 1 else ''))
Path(sys.argv[2]).write_text(json.dumps(out, indent=1), encoding='utf8')
print(out['fixed']['args'] + '|' + out['adaptive']['args'])
