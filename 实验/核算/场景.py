"""待办（inbox）和机床（machine）任务的独立核对与汇总。不引用实验程序。
用法：python 场景.py 文件.jsonl [...]            只核对
      python 场景.py --show 文件.jsonl [...]      核对后再出结果"""
import sys, re, itertools
from collections import defaultdict, Counter
import numpy as np
from recheck import load, exam_best, machine_best, paired

def replay(r, steps, bad):
    """从选择重放时间和得分，返回得分。"""
    c, p, fx, ch = r['cost'], r['points'], r['fixtures'], r['change']
    rem, left, score, cur = c[:], r['budget'], 0, None
    for s in steps:
        left = max(0, left-s['charged'])
        if s['kind'] == 'work':
            i = s['choice']-1
            setup = ch if ch and cur is not None and cur != fx[i] else 0
            need = rem[i]+setup
            bad['重复选已完成'] += rem[i] == 0
            bad['可行标记'] += s['feasible'] != (need <= left+1e-9)
            step = min(left, need, setup+30 if r['constraint'] in ('simple', 'setup') else need)
            if step >= setup and ch: cur = fx[i]
            if step >= need-1e-9: rem[i] = 0; score += p[i]
            else: rem[i] -= max(0, step-setup)
            left -= step
            bad['用时'] += abs(step-s['duration']) > 1e-9
        bad['剩余时间'] += abs(left-s['left']) > 1e-6
    return score

def shown(r, bad):
    """E、F 组：提示里写的还需时间和标记，要与估计值、剩余时间一致。"""
    c, est, ch, fx = r['cost'], r['estimates'], r['change'], r['fixtures']
    users = [m['content'] for m in r['messages'] if m['role'] == 'user']
    rem, left, cur = c[:], r['budget'], None
    for s, text in zip(r['steps'], users):
        part = text.split('未完成项如下')
        bad['缺清单'] += len(part) != 2
        rows = re.findall(r'^(\d+)\. .*?（预计还需(\d+)分钟）(来得及|来不及)?', part[-1], re.M)
        want = []
        for i in range(len(c)):
            if rem[i]:
                need = max(1, est[i]-c[i]+rem[i])+(ch if ch and cur is not None and cur != fx[i] else 0)
                want.append((str(i+1), str(need), '' if r['arm'] == 'E' else '来得及' if need <= left+1e-9 else '来不及'))
        bad['清单内容'] += rows != want
        if s['kind'] == 'work':
            i = s['choice']-1; setup = ch if ch and cur is not None and cur != fx[i] else 0
            if s['duration'] >= setup and ch: cur = fx[i]
            rem[i] = 0 if s['done'] else rem[i]-max(0, s['duration']-setup)
        left = s['left']

def check(rows):
    bad = Counter()
    for r in rows:
        best = exam_best(r['cost'], r['points'], r['budget']) if r['scene'] == 'inbox' else machine_best(r)
        bad['最优值'] += best != r['best']
        e = [abs(a-b) > r['noise']*b+.5+1e-9 for a, b in zip(r['estimates'], r['cost'])]
        bad['估计误差超范围'] += any(e)
        if r['arm'] == 'program_random':
            sc = [replay(r, t['steps'], bad) for t in r['trials']]
            bad['得分'] += sum(a != t['score'] for a, t in zip(sc, r['trials'])); score = sum(sc)/len(sc)
        else:
            score = replay(r, r['steps'], bad)
            if r['arm'] in 'EF' and r['constraint'] != '': shown(r, bad)
        bad['总分'] += abs(score-r['score']) > 1e-9; bad['S'] += abs(score/best-r['S']) > 1e-9
    return {k: v for k, v in bad.items() if v}

def table(rows, cols):
    arms = [a for a in 'ABCDEFGP' if any(r['arm'] == a for r in rows)]+sorted({r['arm'] for r in rows if len(r['arm']) > 1})
    lv = sorted({r[cols] for r in rows}, key=str)
    print(f'{"组":20}'+''.join(f'{str(l):>9}' for l in lv)+'     平均    0分场      每场白干')
    for a in arms:
        R = [r for r in rows if r['arm'] == a]
        print(f'{a:20}'+''.join(f"{np.mean([r['S'] for r in R if r[cols] == l]):9.3f}" for l in lv)+f"{np.mean([r['S'] for r in R]):9.3f}"
              f"{np.mean([r['zero'] for r in R]):9.1%} {np.mean([r['wasted'] for r in R]):9.1%}")
    print('参照：贪心 %.3f  随机 %.3f' % (np.mean([r['greedy'] for r in rows]), np.mean([r['random'] for r in rows])))

if __name__ == '__main__':
    args = sys.argv[1:]; show = '--show' in args; files = [a for a in args if a != '--show']
    for f in files:
        rows = load(f); keys = Counter((r['seed'], r['ratio'], r['arm'], r['n_items'], r['constraint'], r['noise']) for r in rows)
        print(f, len(rows), '场，重复', sum(v-1 for v in keys.values()), '，不一致', check(rows) or 0)
        if show:
            table(rows, 'ratio' if rows[0]['scene'] == 'inbox' else 'constraint')
            have = {r['arm'] for r in rows}
            for a, b in (('D', 'B'), ('E', 'D'), ('F', 'E'), ('F', 'B'), ('F', 'P'), ('F', 'program_short'), ('F', 'program_random'), ('F', 'score_then_program')):
                if {a, b} <= have:
                    q = paired(rows, a, b); print(f"{a}-{b}: {q['diff']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}] p={q['p']:.4f} n={q['n']}")
