运行 python machine.py submit M03。完成后本目录 result.json 为数组，每行为 [序号,x,y]，序号从 1 开始，未提及的列忽略。
x 为转速 rpm，y 为每转进给微米。依次输出进给速度 mm/min 的千分之一毫米整数值，即 x*y。将答案直接写入 answer.json，只用 JSON 整数和数组。返回工作目录用 python done.py M03 提交。
