def solve(data):
    rects = ''.join('<rect x="{0}" y="{1}" width="8" height="{2}"/>'.format(10 * i, 100 - v, v) for i, v in enumerate(data))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">' + rects + '</svg>'
