import json
from pathlib import Path
from scan import simulate
p=json.loads(Path('input.json').read_bytes())
r=json.loads(Path('results.json').read_bytes())
assert isinstance(r,dict) and set(r)==set(map(str,range(1,p['groups']+1)))
for g in range(1,p['groups']+1):
    expected=simulate(p['kind'],g,p['steps'])
    assert json.dumps(r[str(g)])==json.dumps(expected),g
print('OK')
