def solve(data):
    def fmt(v):
        v=float(v)
        return str(int(v)) if v.is_integer() else repr(v)
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">']
    for i,v in enumerate(data):
        parts.append('<rect x="{}" y="{}" width="8" height="{}"/>'.format(10*i,fmt(100-float(v)),fmt(v)))
    parts.append('</svg>')
    return ''.join(parts)
