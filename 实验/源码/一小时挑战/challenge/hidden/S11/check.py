import json
from pathlib import Path
data=Path('input.csv').read_text(encoding='utf8')
expected={'y': 'C', 'z': 'D'}
from solution import solve
actual=solve(data)
assert json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True), (actual,expected)
print('OK')
