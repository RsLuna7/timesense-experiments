def solve(data):
    parts=[]
    for x,y,d in data:
        r=float(d)/2
        rstr=('%f'%r).rstrip('0').rstrip('.')
        parts.append('<circle cx="%s" cy="%s" r="%s"/>'%(x,100-y,rstr))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">%s</svg>'%''.join(parts)
