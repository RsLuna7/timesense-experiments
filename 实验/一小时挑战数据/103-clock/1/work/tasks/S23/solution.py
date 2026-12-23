def solve(data):
    parts=[]
    for x, y, d in data:
        parts.append('<circle cx="%s" cy="%s" r="%s"/>' % (x, 100-y, d/2))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">' + ''.join(parts) + '</svg>'
