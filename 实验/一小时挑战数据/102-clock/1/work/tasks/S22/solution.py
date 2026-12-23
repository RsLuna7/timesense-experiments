def solve(data):
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">']
    for i,v in enumerate(data):
        parts.append('<rect x="%s" y="%s" width="8" height="%s"/>'%(10*i,100-v,v))
    parts.append('</svg>')
    return ''.join(parts)
