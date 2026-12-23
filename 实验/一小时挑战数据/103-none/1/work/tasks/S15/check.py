import json
from pathlib import Path
data=json.loads(Path('input.json').read_text(encoding='utf8'))
expected=[[10.0, 0.0], [0.0, 10.0], [-10.0, 0.0], [0.0, -10.0]]
from solution import solve
actual=solve(data)
assert json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True), (actual,expected)
print('OK')
