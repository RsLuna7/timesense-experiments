def solve(data):
    def fmt(v):
        v=float(v)
        return str(int(v)) if v.is_integer() else repr(v)
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">']
    for x,y,d in data:
        parts.append('<circle cx="{}" cy="{}" r="{}"/>'.format(fmt(x),fmt(100-float(y)),fmt(float(d)/2)))
    parts.append('</svg>')
    return ''.join(parts)
