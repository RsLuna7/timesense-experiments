import json
from pathlib import Path
data=json.loads(Path('input.json').read_text(encoding='utf8'))
expected={'id': 'A', 'rate': 50, 'units': 'mm', 'alarm': True}
actual={**data,**json.loads(Path('config.json').read_bytes())}
assert json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True), (actual,expected)
print('OK')
