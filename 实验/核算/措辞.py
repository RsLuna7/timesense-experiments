"""实验一：三种措辞下的主要比较与中途换题率（用法：python 措辞.py）。"""
from recheck import *
D='../本地Qwen/实验一/'
W={0:['w0a','w0b'],1:['w1'],2:['w2']}
R={w:load(*[D+f+'.jsonl' for f in fs]) for w,fs in W.items()}
P=[('B','A'),('C','B'),('D','B'),('E','D'),('F','E'),('G','F'),('F','B')]
def holm(ps):
    o=sorted(range(len(ps)),key=lambda i:ps[i]); out=[0]*len(ps); m=0
    for k,i in enumerate(o): m=max(m,min(1,ps[i]*(len(ps)-k))); out[i]=m
    return out
main=[paired(R[0],a,b)['p'] for a,b in(('F','E'),('D','B'),('B','A'))]
print('主要比较（措辞0）Holm 校正 p：F-E, D-B, B-A =',[round(x,4) for x in holm(main)])
for a,b in P:
    q=[paired(R[w],a,b) for w in R]
    print(f'{a}-{b}','  '.join(f"{x['diff']:+.3f} [{x['lo']:+.3f},{x['hi']:+.3f}]" for x in q))
