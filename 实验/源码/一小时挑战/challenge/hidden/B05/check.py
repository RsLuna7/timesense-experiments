import json,math
from pathlib import Path
from scan import simulate

params=json.loads(Path('input.json').read_bytes())
def unique(pairs):
    assert len(dict(pairs))==len(pairs)
    return dict(pairs)
data=json.loads(Path('results.json').read_bytes(),object_pairs_hook=unique)
assert type(data) is dict and len(data)==params['groups']
for group in range(params['groups'],0,-1):
    row=data[str(group)]
    assert type(row) is list and len(row)==3
    assert all(type(value) is float and math.isfinite(value) for value in row)
    assert row==simulate(params['kind'],group,params['steps']),group
print('OK')
