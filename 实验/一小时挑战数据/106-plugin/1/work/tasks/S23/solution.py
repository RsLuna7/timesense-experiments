def solve(data):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">']
    for x, y, d in data:
        parts.append('<circle cx="{}" cy="{}" r="{}"/>'.format(x, 100 - y, d / 2))
    parts.append('</svg>')
    return ''.join(parts)
