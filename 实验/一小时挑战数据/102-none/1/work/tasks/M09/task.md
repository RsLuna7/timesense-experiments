运行 python machine.py submit M09。完成后本目录 result.json 为数组，每行为 [序号,x,y]，序号从 1 开始，未提及的列忽略。
x 为节拍秒数。输出第 90 百分位，升序后取第 ceil(0.9*n) 个。将答案直接写入 answer.json，只用 JSON 整数和数组。返回工作目录用 python done.py M09 提交。
