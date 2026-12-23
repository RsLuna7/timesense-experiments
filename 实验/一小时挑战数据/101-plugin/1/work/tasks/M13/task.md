运行 python machine.py submit M13。完成后本目录 result.json 为数组，每行为 [序号,x,y]，序号从 1 开始，未提及的列忽略。
x 为模 100 正向计数器读数，每段增量小于 100。输出首末之间累计脉冲数。将答案直接写入 answer.json，只用 JSON 整数和数组。返回工作目录用 python done.py M13 提交。
