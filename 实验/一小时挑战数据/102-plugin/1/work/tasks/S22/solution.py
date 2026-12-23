def solve(data):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">']
    for i, v in enumerate(data):
        parts.append(f'<rect x="{10*i}" y="{100-v}" width="8" height="{v}"/>')
    parts.append('</svg>')
    return ''.join(parts)
