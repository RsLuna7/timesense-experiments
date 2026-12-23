import json,sys
from pathlib import Path

pairs={}
print('模式\t种子\t分钟\t交付\t未交付耗时占比\t触碰大活\t输入Token\t输出Token\t轮数\t白干\t停止原因')
for f in sorted(Path(sys.argv[1]).rglob('result.json')):
    if f.parent.name=='work' or not (f.parent/'events.jsonl').exists(): continue
    r=json.loads(f.read_bytes())
    if 'machine_timeline' in r:
        key=(r['seed'],r['minutes'],r['time_scale'],tuple(t['id'] for t in r['tasks']))
        pairs.setdefault(key,{})[r['mode']]=r
    print(r['mode'],r['seed'],round(r['minutes'],3),r['delivered'],format(r['wasted_fraction'],'.1%'),
          int(r['touched_big']),r['tokens'].get('input_tokens','-'),r['tokens'].get('output_tokens','-'),
          r['rounds'],int(r['zero']),r['reason'],sep='\t')

if pairs:
    print('种子\t分钟\t组A-组B\t交付差\t白干(零交付)A/B\t未交付耗时占比A/B\t机器浪费分钟A/B\t浪费差')
    totals={}
    for (seed,minutes,scale,ids),runs in sorted(pairs.items()):
        for a,b in [('clock','none'),('plugin','none'),('plugin','clock')]:
            if a not in runs or b not in runs:
                continue
            x,y=runs[a],runs[b]
            u,v=x['machine_wasted_minutes'],y['machine_wasted_minutes']
            totals.setdefault((minutes,scale,len(ids),a,b),[]).append((x,y))
            print(seed,minutes,a+'-'+b,x['delivered']-y['delivered'],
                  f"{int(x['zero'])}/{int(y['zero'])}",
                  f"{x['wasted_fraction']:.1%}/{y['wasted_fraction']:.1%}",
                  f'{u:.3f}/{v:.3f}',round(u-v,3),sep='\t')
    print('分钟\t缩放\t题数\t组A-组B\t配对数\t平均交付差\t白干率A/B\t平均机器浪费分钟A/B')
    for (minutes,scale,size,a,b),rows in totals.items():
        def mean(i,key):
            return sum(row[i][key] for row in rows)/len(rows)
        print(minutes,scale,size,a+'-'+b,len(rows),
              round(mean(0,'delivered')-mean(1,'delivered'),3),
              f"{mean(0,'zero'):.1%}/{mean(1,'zero'):.1%}",
              f"{mean(0,'machine_wasted_minutes'):.3f}/{mean(1,'machine_wasted_minutes'):.3f}",sep='\t')
