def solve(data):
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">']
    for i,v in enumerate(data):
        parts.append('<rect x="{}" y="{}" width="8" height="{}"/>'.format(10*i,100-v,v))
    parts.append('</svg>')
    return ''.join(parts)
