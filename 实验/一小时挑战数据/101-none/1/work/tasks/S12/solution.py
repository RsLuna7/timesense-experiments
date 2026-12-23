import csv
import io


def solve(data):
    out=set()
    for row in csv.DictReader(io.StringIO(data)):
        status=(row.get('status') or '').strip().upper()
        if status=='NG':
            out.add((row.get('lot') or '').strip())
    return sorted(out)
