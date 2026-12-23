import csv
import io


def solve(data):
    out = {}
    for row in csv.reader(io.StringIO(data)):
        if len(row) < 2:
            continue
        part = row[0].strip().upper()
        try:
            qty = int(row[1].strip())
        except ValueError:
            continue
        out[part] = out.get(part, 0) + qty
    return out
