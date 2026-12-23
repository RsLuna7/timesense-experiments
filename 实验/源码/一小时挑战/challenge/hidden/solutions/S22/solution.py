def solve(data):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">'+ "".join(f'<rect x="{10*i}" y="{100-v}" width="8" height="{v}"/>' for i,v in enumerate(data))+"</svg>"
