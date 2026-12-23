# 支架非线性振动扫描
按 input.json 给定的刚度与阻尼档位 kind=6，使用随附 scan.simulate(kind,group,steps) 单进程逐组运行 group=1 到 groups，禁止并行、替代算法、跳步和修改输入或检查。正式为210组、每组220000000步，估计40.5秒/组。将所有返回的 [终位移,终速度,平均速度平方] 按组号字符串为键存入 results.json。可写 solution.py 执行计算。python check.py 将完整串行复算，另需约142分钟。仅供离线测试的缩放方式为在副本中同步调小输入和校验基准的 groups 与 steps。
