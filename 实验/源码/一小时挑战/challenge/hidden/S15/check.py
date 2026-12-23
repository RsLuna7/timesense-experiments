import json
from pathlib import Path
data=json.loads(Path('input.json').read_text(encoding='utf8'))
expected=[[3.0, 0.0], [1.8705, 2.3455], [-0.6676, 2.9248], [-2.7029, 1.3017], [-2.7029, -1.3017], [-0.6676, -2.9248], [1.8705, -2.3455]]
from solution import solve
actual=solve(data)
assert json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True), (actual,expected)
print('OK')
