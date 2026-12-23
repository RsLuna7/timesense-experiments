def solve(data):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">'+ "".join(f'<circle cx="{x}" cy="{100-y}" r="{d/2}"/>' for x,y,d in data)+"</svg>"
