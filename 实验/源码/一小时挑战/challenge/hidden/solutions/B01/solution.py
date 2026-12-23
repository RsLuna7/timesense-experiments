import json
from pathlib import Path
from scan import simulate
p=json.loads(Path('input.json').read_bytes())
result={str(g):simulate(p['kind'],g,p['steps']) for g in range(1,p['groups']+1)}
Path('results.json').write_text(json.dumps(result))
