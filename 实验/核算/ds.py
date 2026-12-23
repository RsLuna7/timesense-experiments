from recheck import *
D='../第二模型/data/'
e=load(D+'exam.jsonl'); m=load(D+'machine.jsonl'); t=load(D+'think.jsonl')
print('限时考试',len(e),'不一致',check(e)); show(e,[('F','E'),('D','B'),('E','D'),('F','B')])
print('\n排产',len(m),'不一致',check(m,True)); show(m,[('F','E'),('E','B'),('F','B')]); print(); show(m,[],'constraint')
print('\n思考',len(t),'不一致',check(t)); show(t,[('F','B')])
off=[r for r in e if r['seed']<10030 and r['ratio'] in(.25,.55) and r['arm'] in 'BF']
print('同题不思考'); show(off,[('F','B')])
for a in 'BF': print(a,'思考Token/场',np.mean([sum(s['think_tokens'] for s in r['steps']) for r in t if r['arm']==a]))
