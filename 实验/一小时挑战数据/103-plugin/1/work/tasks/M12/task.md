运行 python machine.py submit M12。完成后本目录 result.json 为数组，每行为 [序号,x,y]，序号从 1 开始，未提及的列忽略。
x、y 为坐标。按到 (50,50) 的欧氏距离从小到大输出最近三个孔的序号，同距序号小者优先。将答案直接写入 answer.json，只用 JSON 整数和数组。返回工作目录用 python done.py M12 提交。
