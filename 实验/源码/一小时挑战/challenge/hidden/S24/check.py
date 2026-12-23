import json
from pathlib import Path
data=json.loads(Path('input.json').read_text(encoding='utf8'))
expected={'id': 'B', 'alarm': True, 'extra': [1], 'rate': 50, 'units': 'mm'}
actual={**data,**json.loads(Path('config.json').read_bytes())}
assert json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True), (actual,expected)
print('OK')
