import json
from pathlib import Path
data=json.loads(Path('input.json').read_text(encoding='utf8'))
expected=[[5, 1], [0, 3]]
from solution import solve
actual=solve(data)
assert json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True), (actual,expected)
print('OK')
