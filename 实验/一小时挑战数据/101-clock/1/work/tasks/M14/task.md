运行 python machine.py submit M14。完成后本目录 result.json 为数组，每行为 [序号,x,y]，序号从 1 开始，未提及的列忽略。
x 为炉温 ℃。按顺序列出所有从低温到高温（前值<60 且当前>=60）的当前序号。将答案直接写入 answer.json，只用 JSON 整数和数组。返回工作目录用 python done.py M14 提交。
