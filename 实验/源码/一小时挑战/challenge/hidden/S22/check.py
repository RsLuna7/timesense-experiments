import json
from pathlib import Path
data=json.loads(Path('input.json').read_text(encoding='utf8'))
expected='<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100"><rect x="0" y="100" width="8" height="0"/><rect x="10" y="0" width="8" height="100"/><rect x="20" y="75" width="8" height="25"/></svg>'
from solution import solve
actual=solve(data)
import xml.etree.ElementTree as ET
def parse(xml):
    node=ET.fromstring(xml)
    assert node.tag=='{http://www.w3.org/2000/svg}svg'
    return node
ref,out=parse(expected),parse(actual)
assert len(ref)==len(out)
for u,v in zip(ref.iter(),out.iter(),strict=True):
    assert u.tag==v.tag
    for k,val in u.attrib.items():
        assert abs(float(val)-float(v.attrib[k]))<1e-6
print('OK')
