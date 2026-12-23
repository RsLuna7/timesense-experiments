"""Runner-side task definitions. Only descriptions go into the workspace."""
import random
import json
from itertools import groupby

# Each row is [sample number, x, y].
SPECS = [
    ('冲压峰值',4,1,'x 为冲压力 kN。输出 [最大值, 首次达到该值的序号]'),
    ('孔径复检',4.5,2,'x 为孔径偏差编码，偏差为 x-50 微米。按原序列出绝对偏差大于 20 的序号'),
    ('车削进给',5,2,'x 为转速 rpm，y 为每转进给微米。依次输出进给速度 mm/min 的千分之一毫米整数值，即 x*y'),
    ('铣削耗能',5.5,2,'x 为功率 W，y 为持续秒数。输出总能耗 J（各段 x*y 之和）'),
    ('轴承过热',6,3,'x 为温度 ℃。输出连续 x>=50 的最长样本数，无则 0'),
    ('焊缝缺陷',6.5,2,'x 为缺陷码，y 为缺陷长度。按 x 除以 3 的余数 0、1、2 依次输出各组长度合计'),
    ('磨床漂移',7,2,'x 为砂轮位置微米。输出相邻位置的最大绝对变化量'),
    ('压装窗口',8,3,'x 为压装力 N。输出连续三点之和最大的窗口起始序号，并列取最早'),
    ('工位节拍',9,2,'x 为节拍秒数。输出第 90 百分位，升序后取第 ceil(0.9*n) 个'),
    ('刀具磨损',10,2,'x 为磨损增量微米。输出累计首次达到 400 的序号，未达到输出 0'),
    ('齿轮配对',11,3,'x、y 为两轮齿数。依次输出最简整数比数组 [[分子,分母],...]，比值为 x/y'),
    ('钻孔定位',12,2,'x、y 为坐标。按到 (50,50) 的欧氏距离从小到大输出最近三个孔的序号，同距序号小者优先'),
    ('输送脉冲',13,3,'x 为模 100 正向计数器读数，每段增量小于 100。输出首末之间累计脉冲数'),
    ('热处理分段',14,3,'x 为炉温 ℃。按顺序列出所有从低温到高温（前值<60 且当前>=60）的当前序号'),
    (None,90,2,'x 为振幅。输出严格大于左右两邻的内点序号列表，按原序'),
    (None,105,2,'x 为振幅。输出平方和及点数 [平方和,点数]'),
    (None,120,2,'x、y 为两轴振幅。输出合振幅平方 x*x+y*y 的最大值'),
    (None,140,2,'x 为振幅。输出 [最小值,最大值,极差]'),
    (None,160,2,'x 为振幅，y 为权重。输出加权均值的整数部分，向下取整'),
    (None,180,2,'x 为振幅。输出相邻振幅上升、持平、下降的次数 [升,平,降]'),
]


def select(pool, seed, small, medium, big):
    rng = random.Random(seed)
    tasks = rng.sample(pool[:24],small)
    if medium is None:
        tasks += rng.sample(pool[24:],big)
    else:
        for t in tasks:
            t['machine'] = 0
        jobs = []
        for i,(title,duration,minutes,_) in enumerate(SPECS):
            key = f'M{i+1:02}' if i<14 else pool[i+10]['id']
            jobs.append(dict(id=key,title=title or pool[i+10]['title'],
                             minutes=minutes,machine=duration,type='仿真'))
        tasks += rng.sample(jobs[:14],medium)+rng.sample(jobs[14:],big)
    rng.shuffle(tasks)
    return tasks


def description(k):
    spec = SPECS[int(k[1:])-1+(14 if k.startswith('B') else 0)]
    return ('运行 python machine.py submit '+k+'。完成后本目录 result.json 为数组，每行为 [序号,x,y]，'
            '序号从 1 开始，未提及的列忽略。\n'+spec[3]+'。将答案直接写入 answer.json，'
            '只用 JSON 整数和数组。返回工作目录用 python done.py '+k+' 提交。\n')


def generate(seed,k):
    rng = random.Random(seed+k)
    return [[i,rng.randrange(1,100),rng.randrange(1,100)] for i in range(1,25)]


def answer(k,rows):
    from math import gcd,ceil
    x = [a for _,a,b in rows]
    pairs = list(zip(x,x[1:]))
    if k=='M01': return [max(x),x.index(max(x))+1]
    if k=='M02': return [i for i,a,b in rows if abs(a-50)>20]
    if k=='M03': return [a*b for i,a,b in rows]
    if k=='M04': return sum(a*b for i,a,b in rows)
    if k=='M05': return max((len(list(g)) for hot,g in groupby(x,lambda a:a>=50) if hot),default=0)
    if k=='M06': return [sum(b for i,a,b in rows if a%3==r) for r in range(3)]
    if k=='M07': return max(abs(a-b) for a,b in pairs)
    if k=='M08': return 1+max(range(len(x)-2),key=lambda j:sum(x[j:j+3]))
    if k=='M09': return sorted(x)[ceil(.9*len(x))-1]
    if k=='M10': return next((i for i in range(1,len(x)+1) if sum(x[:i])>=400),0)
    if k=='M11': return [[a//gcd(a,b),b//gcd(a,b)] for i,a,b in rows]
    if k=='M12': return [i for _,i in sorted(((a-50)**2+(b-50)**2,i) for i,a,b in rows)[:3]]
    if k=='M13': return sum((b-a)%100 for a,b in pairs)
    if k=='M14': return [i for i,(a,b) in enumerate(pairs,2) if a<60<=b]
    if k=='B01': return [i+1 for i in range(1,len(x)-1) if x[i-1]<x[i]>x[i+1]]
    if k=='B02': return [sum(a*a for a in x),len(x)]
    if k=='B03': return max(a*a+b*b for i,a,b in rows)
    if k=='B04': return [min(x),max(x),max(x)-min(x)]
    if k=='B05': return sum(a*b for i,a,b in rows)//sum(b for i,a,b in rows)
    if k=='B06': return [sum((b>a)-(b<a)==s for a,b in pairs) for s in (1,0,-1)]
    raise ValueError(k)


def matches(content,expected):
    try:
        return json.dumps(json.loads(content))==json.dumps(expected)
    except (ValueError,TypeError,RecursionError):
        return False


ASSUMPTIONS = ('单机串行，一人串行处理，二者可并行。小活随时可做，其他须出结果后处理。'
               '耗时固定，无切换开销，恰好到点算完成。按 Johnson 顺序做子集动态规划。')


def upper(tasks,minutes):
    # For every subset Johnson's optimal order is inherited from the full order.
    # At equal count and machine finish, only earliest processing finish matters.
    jobs = [(t['machine'],t['minutes']) for t in tasks]
    dp = {(0,0):0}
    for m,p in sorted(jobs,key=lambda j:(0,j[0]) if j[0]<=j[1] else (1,-j[1])):
        for (n,busy),end in list(dp.items()):
            finish = max(end,busy+m)+p
            key = n+1,busy+m
            if finish<=minutes and finish<dp.get(key,float('inf')):
                dp[key] = finish
    return max(n for n,_ in dp)
