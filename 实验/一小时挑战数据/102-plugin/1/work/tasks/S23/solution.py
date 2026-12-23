def solve(data):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">']
    for x, y, d in data:
        r = d/2
        parts.append(f'<circle cx="{x}" cy="{100-y}" r="{r}"/>')
    parts.append('</svg>')
    return ''.join(parts)
