"""论文图表：只读实验数据，输出 SVG 到本文件夹，并打印正文要用的数字。
用法（在本文件夹）：python -B 画图.py
"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
EXP = HERE.parents[2] / '实验'
Q1 = EXP / '本地Qwen' / '实验一'
Q2 = EXP / '本地Qwen' / '实验二'
DS = EXP / '第二模型' / 'data'

plt.rcParams.update({
    'font.sans-serif': ['Microsoft YaHei', 'SimHei'], 'axes.unicode_minus': False,
    'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.edgecolor': '#666666', 'axes.labelcolor': '#191919', 'xtick.color': '#666666',
    'ytick.color': '#666666', 'svg.fonttype': 'path',
})
BLUE, ORANGE, GREY, LIGHT, INK, INK2 = '#257de0', '#f47230', '#9c9c9c', '#d9d9d9', '#191919', '#666666'


def load(*paths):
    return [json.loads(l) for p in paths for l in open(p, encoding='utf8') if l.strip()]


W = {0: load(Q1 / 'w0a.jsonl', Q1 / 'w0b.jsonl'), 1: load(Q1 / 'w1.jsonl'), 2: load(Q1 / 'w2.jsonl')}
DSE = load(DS / 'exam.jsonl')
RL = load(EXP / '本地Qwen' / '对照组' / 'relist_w0f.jsonl')  # R 组：只重列原题（后加，f16 正式批）
RLW = {0: RL, 1: load(EXP / '本地Qwen' / '对照组' / 'relist_w1.jsonl'), 2: load(EXP / '本地Qwen' / '对照组' / 'relist_w2.jsonl')}
MC10 = load(EXP / '本地Qwen' / '实验三机床' / 'machine0_10.jsonl')  # 实验三 机床 10 件，预计时间准确
MC50 = load(EXP / '本地Qwen' / '实验三机床' / 'machine50.jsonl')  # 实验三 机床 10 件，预计时间误差 50%
IB50 = load(EXP / '本地Qwen' / '实验四待办' / 'inbox50.jsonl')  # 实验四 待办事项，预计时间误差 50%
IB0 = load(EXP / '本地Qwen' / '实验四待办' / 'inbox0f.jsonl')  # 实验四 待办事项，预计时间准确
T2 = {k: load(Q2 / f'{k}.jsonl') for k in ['off', 'free_nocharge', 'free', 'fixed', 'adaptive']}
rng = np.random.default_rng(20261223)


def seed_means(rows, arm):
    d = defaultdict(list)
    for r in rows:
        if r['arm'] == arm:
            d[r['seed']].append(r['S'])
    return {s: np.mean(v) for s, v in d.items()}


def diff(rows_a, a, rows_b, b):
    """按 seed 配对：先在各档松紧上平均，再求差；返回均值和 95% 自助区间。"""
    x, y = seed_means(rows_a, a), seed_means(rows_b, b)
    d = np.array([x[s] - y[s] for s in sorted(set(x) & set(y))])
    g = np.random.default_rng(20261223)  # 每个比较用同一种子，结果不随计算顺序变化
    boot = d[g.integers(0, len(d), (20000, len(d)))].mean(1)
    return d.mean(), np.quantile(boot, .025), np.quantile(boot, .975), len(d)


def mean_s(rows, arm, ratio=None):
    return np.mean([r['S'] for r in rows if r['arm'] == arm and (ratio is None or r['ratio'] == ratio)])


def save(fig, name):
    fig.savefig(HERE / name, bbox_inches='tight')
    plt.close(fig)


# 图 1：同一套题的两次运行（第 10079 套，措辞 0，时间 25%）
def fig_example():
    rec = {r['arm']: r for r in W[0] if r['seed'] == 10079 and r['ratio'] == .25 and r['arm'] in 'BF'}
    fig, ax = plt.subplots(figsize=(6.2, 1.9))
    rows = [('F', '装插件（F）'), ('B', '只说总时间（B）')]
    for y, (arm, label) in enumerate(rows):
        r = rec[arm]
        done = {i for i, (c, u) in enumerate(zip(r['cost'], r['used'])) if u == c}
        t = 0
        for s in r['steps']:
            if s['kind'] != 'work' or not s['duration']:
                continue
            i = s['choice'] - 1
            ax.barh(y, s['duration'], left=t, height=.55, color=BLUE if i in done else ORANGE,
                    edgecolor='white', linewidth=2)
            ax.text(t + s['duration'] / 2, y, f'第{i+1}题', ha='center', va='center', color='white', fontsize=8)
            t += s['duration']
        ax.text(51, y, f"得 {r['score']} 分 / 满分 {r['best']}", va='center', color=INK, fontsize=9)
    ax.set_yticks(range(2), [l for _, l in rows])
    ax.set_xlim(0, 50)
    ax.set_xlabel('考试时间（秒），总共 50 秒')
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label='做完并得分'), Patch(color=ORANGE, label='没做完，白花的时间')],
              loc='upper center', bbox_to_anchor=(.45, 1.32), ncol=2, frameon=False, fontsize=8)
    save(fig, '图1_同题两次运行.svg')
    c = rec['B']
    print('图1 题目', list(zip(c['cost'], c['points'])), '预算', c['budget'])


# 图 2：时间插件在智能体中的位置（示意图，不含数据）
def fig_plugin():
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    ax.set_xlim(0, 10.75); ax.set_ylim(0, 5.25); ax.axis('off')
    def box(x, y, w, h, title, body, fill='white', edge=INK2):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.12',
                                    fc=fill, ec=edge, lw=1.2))
        ax.text(x + w / 2, y + h - .28, title, ha='center', va='top', fontsize=9, color=INK, weight='bold')
        ax.text(x + w / 2, y + h - .72, body, ha='center', va='top', fontsize=7.6, color=INK2, linespacing=1.5)
    def arrow(a, b, label, rad=0.0, lx=0, ly=0):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=12, lw=1.3, color=INK2,
                                     connectionstyle=f'arc3,rad={rad}'))
        mx, my = (a[0] + b[0]) / 2 + lx, (a[1] + b[1]) / 2 + ly
        ax.text(mx, my, label, ha='center', va='center', fontsize=7.3, color=INK,
                bbox=dict(fc='white', ec='none', pad=1.2))
    box(0.45, 2.95, 5.5, 1.8, '时间插件', '智能体框架里的普通程序，不含 AI，不需训练\n每步算出：剩余时间、每件还需多久、来不来得及', fill='#e8f1fc', edge=BLUE)
    box(4.1, 0.25, 2.3, 1.35, '大模型', '读消息\n选下一件任务')
    box(0.0, 0.25, 2.3, 1.35, '执行环境', '把所选任务\n推进一步')
    arrow((4.6, 2.93), (5.3, 1.62), '任务状态\n附在消息里', lx=.6)
    arrow((4.1, .92), (2.32, .92), '选择：第 4 题', ly=.25)
    arrow((1.1, 1.62), (1.8, 2.93), '本步耗时\n15 秒', lx=-.6)
    ax.text(3.2, 5.1, '用户给出：任务清单 + 截止时间', ha='center', fontsize=7.6, color=INK2)
    ax.annotate('', xy=(3.2, 4.78), xytext=(3.2, 5.03), arrowprops=dict(arrowstyle='-|>', color=INK2, lw=1.2))
    ax.text(3.2, 2.2, '每一步循环一次', ha='center', fontsize=7.6, color=INK2, style='italic')
    ex = ('剩余35秒。\n未完成的题：\n第1题（还需30秒，35分）来得及\n第2题（还需50秒，50分）来不及\n'
          '第3题（还需75秒，95分）来不及\n第4题（还需20秒，20分）来得及\n第6题（还需10秒，15分）来得及')
    ax.add_patch(FancyBboxPatch((7.05, 0.55), 3.55, 3.9, boxstyle='round,pad=0.02,rounding_size=0.12',
                                fc='#f5f5f5', ec=LIGHT, lw=1))
    ax.text(8.78, 4.22, '插件输出示例（F 组）', ha='center', va='top', fontsize=8, color=INK, weight='bold')
    ax.text(7.2, 3.75, ex, ha='left', va='top', fontsize=7.4, color=INK, linespacing=1.6)
    save(fig, '图2_插件示意.svg')


# 图 3：逐级得分（措辞 0）
def fig_levels():
    R = W[0] + RL
    arms = 'ABCDREFG'
    names = ['A\n不提时间', 'B\n开场说\n总时间', 'C\n可查时钟', 'D\n每步报\n剩余时间', 'R\n只重列\n原题*',
             'E\n进度清单', 'F\n加“来得及”\n标记', 'G\n直接给\n建议']
    m = [mean_s(R, a) for a in arms]
    greedy = np.mean([r['greedy'] for r in W[0]]); rand = np.mean([r['random'] for r in W[0]])
    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    cols = [GREY] * 4 + ['#8fbdf0', BLUE, BLUE, LIGHT]
    bars = ax.bar(range(8), m, color=cols, width=.62, edgecolor='white', linewidth=2)
    bars[4].set_hatch('///'); bars[4].set_edgecolor('white')
    for i, v in enumerate(m):
        ax.text(i, v + .015, f'{v*100:.1f}', ha='center', color=INK, fontsize=8)
    for v, lab in ((greedy, f'贪心规则 {greedy*100:.1f}'), (rand, f'随机选题 {rand*100:.1f}')):
        ax.axhline(v, color=INK2, lw=1, ls='--', zorder=0)
        ax.text(-.5, v + .015, lab, ha='left', color=INK2, fontsize=7.5,
                bbox=dict(facecolor='white', edgecolor='none', pad=1))
    ax.set_xticks(range(8), names, fontsize=7.5)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel('得分占满分的比例（%）')
    ax.set_yticks([0, .25, .5, .75, 1], ['0', '25', '50', '75', '100'])
    save(fig, '图3_逐级得分.svg')
    print('图3 各组', {a: round(v * 100, 1) for a, v in zip(arms, m)}, '贪心', round(greedy * 100, 1), '随机', round(rand * 100, 1))
    for a in 'BDREF':
        print('   ', a, '分档', [round(mean_s(R, a, t) * 100, 1) for t in (.25, .4, .55)])
    for a, b in (('R', 'D'), ('E', 'R'), ('E', 'D')):
        mm, lo, hi, n = diff(R, a, R, b); print(f'   {a}-{b}: {mm*100:+.1f} [{lo*100:+.1f}, {hi*100:+.1f}] n={n}')
    el = [st for r in RL for st in r['steps'] if st['kind'] == 'work' and st['any_feasible']]
    print('   R 不可行选择', round(np.mean([not st['feasible'] for st in el]) * 100, 1), '0分场', sum(r['score'] == 0 for r in RL),
          '白花时间', round(np.mean([r['wasted'] for r in RL]) * 100, 1))


# 图 4：能力探针（措辞 0，seed 10000–10099）
def fig_probe():
    R = W[0]
    arms = 'BCDEF'
    t_ok, f_ok, n = [], [], []
    for a in arms:
        st = [s for r in R if r['arm'] == a for s in r['steps'] if s.get('probes')]
        t_ok.append(np.mean([s['probes'][0]['correct'] for s in st]))
        f_ok.append(np.mean([s['probes'][1]['correct'] for s in st]))
        n.append(len(st))
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    x = np.arange(len(arms)); w = .36
    ax.bar(x - w / 2, t_ok, w, color=GREY, label='“还剩多少秒”答对', edgecolor='white', linewidth=2)
    ax.bar(x + w / 2, f_ok, w, color=BLUE, label='“哪些题还来得及做完”全对', edgecolor='white', linewidth=2)
    for i in range(len(arms)):
        ax.text(x[i] - w / 2, t_ok[i] + .02, f'{t_ok[i]*100:.0f}', ha='center', fontsize=7.5, color=INK)
        ax.text(x[i] + w / 2, f_ok[i] + .02, f'{f_ok[i]*100:.0f}', ha='center', fontsize=7.5, color=INK)
    ax.set_xticks(x, ['B 开场说总时间', 'C 可查时钟', 'D 每步报剩余', 'E 进度清单', 'F 加标记'], fontsize=8)
    ax.set_ylim(0, 1.12); ax.set_yticks([0, .5, 1], ['0', '50', '100'])
    ax.set_ylabel('答对的比例（%）')
    ax.legend(frameon=False, fontsize=8, loc='upper left', ncol=2, bbox_to_anchor=(0, 1.13))
    save(fig, '图4_能力探针.svg')
    print('图4 探针', {a: (round(t * 100, 1), round(f * 100, 1), k) for a, t, f, k in zip(arms, t_ok, f_ok, n)})


# 图 5：每一级的提升，换措辞、换模型
def fig_robust():
    rows = [('Qwen 措辞一', W[0]), ('Qwen 措辞二', W[1]), ('Qwen 措辞三', W[2]), ('DeepSeek', DSE)]
    comps = [('D', 'B', '每步报剩余时间\n（D 比 B）'), ('E', 'D', '加进度清单\n（E 比 D）'), ('F', 'E', '加“来得及”标记\n（F 比 E）')]
    fig, axes = plt.subplots(1, 3, figsize=(6.2, 2.7), sharey=True)
    for ax, (a, b, title) in zip(axes, comps):
        for j, (lab, R) in enumerate(rows):
            m, lo, hi, n = diff(R, a, R, b)
            y = len(rows) - 1 - j
            ax.plot([lo * 100, hi * 100], [y, y], color=INK2, lw=3.5, solid_capstyle='butt')
            for e in (lo, hi):
                ax.plot([e * 100] * 2, [y - .16, y + .16], color=INK2, lw=1.6)
            ax.plot(m * 100, y, 'o', color=BLUE if lo > 0 else GREY, ms=10, mec='white', mew=1.5, zorder=3)
            ax.text(hi * 100 + 1.5, y + .22, f'{m*100:+.1f}', fontsize=7.5, color=INK, va='bottom')
            print(f'图5 {lab} {a}-{b}: {m*100:+.1f} [{lo*100:+.1f}, {hi*100:+.1f}] n={n}')
        ax.axvline(0, color=INK2, lw=.8)
        ax.set_title(title, fontsize=8.5, color=INK)
        ax.set_xlim(-10, 50)
        ax.set_ylim(-.5, len(rows) - .3)
        ax.set_xlabel('百分点', fontsize=8)
    axes[0].set_yticks(range(len(rows)), [l for l, _ in rows][::-1])
    axes[0].tick_params(axis='y', length=0)
    for ax in axes[1:]:
        ax.tick_params(axis='y', length=0)
    save(fig, '图5_各级提升的稳健性.svg')


# 图 6：思考要不要花考试时间（实验二）
def fig_think():
    keys = ['off', 'free_nocharge', 'free', 'fixed', 'adaptive']
    names = ['不思考', '不限时思考\n不计时', '不限时思考\n计时', '每步固定上限\n计时', '按剩余时间分配\n计时']
    b = [mean_s(T2[k], 'B') for k in keys]; f = [mean_s(T2[k], 'F') for k in keys]
    tok = lambda k, a: np.mean([r['tokens'] for r in T2[k] if r['arm'] == a])
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    x = np.arange(len(keys)); w = .36
    ax.bar(x - w / 2, b, w, color=ORANGE, label='只说总时间（B）', edgecolor='white', linewidth=2)
    ax.bar(x + w / 2, f, w, color=BLUE, label='装插件（F）', edgecolor='white', linewidth=2)
    for i in range(len(keys)):
        ax.text(x[i] - w / 2, b[i] + .02, f'{b[i]*100:.0f}', ha='center', fontsize=7.5, color=INK)
        ax.text(x[i] + w / 2, f[i] + .02, f'{f[i]*100:.0f}', ha='center', fontsize=7.5, color=INK)
    ax.axvspan(.5, 1.5, color='#f2f2f2', zorder=-1)
    ax.text(1, 1.15, '理想情况：思考不花时间', ha='center', fontsize=7, color=INK2)
    ax.set_xticks(x, names, fontsize=7.5)
    ax.set_ylim(0, 1.18); ax.set_yticks([0, .5, 1], ['0', '50', '100'])
    ax.set_ylabel('得分占满分的比例（%）')
    ax.legend(frameon=False, fontsize=8, loc='upper right', bbox_to_anchor=(1, 1.16), ncol=2)
    save(fig, '图6_思考的代价.svg')
    for k, bb, ff in zip(keys, b, f):
        th = np.mean([sum(s['charged'] for s in r['steps']) / r['budget'] for r in T2[k] if r['arm'] == 'B'])
        print(f'图6 {k}: B {bb*100:.1f} F {ff*100:.1f}  Token/场 B {tok(k,"B"):.0f} F {tok(k,"F"):.0f}  B 思考占考试 {th*100:.0f}%')


# 图 7：真实计时一小时（Codex + Qwen，101–106，每组每套 1 场）
HOUR = EXP / '一小时挑战数据'


def fig_hour():
    seeds = [101, 102, 103, 104, 105, 106]
    modes = [('none', '不提时限', GREY, 'o', 'none'), ('clock', '告知时限、可查时间', ORANGE, 's', None), ('plugin', '装插件', BLUE, 'D', None)]
    R = {(s, m): json.load(open(HOUR / f'{s}-{m}' / '1' / 'result.json', encoding='utf8')) for s in seeds for m, *_ in modes}
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    for i, s in enumerate(seeds):
        up = R[(s, 'plugin')]['reference_upper']
        ax.plot([up], [i], marker='|', ms=20, mew=1.2, color=INK2, zorder=1)
        for j, (m, lab, col, mk, fc) in enumerate(modes):
            ax.plot(R[(s, m)]['delivered'], i + (j - 1) * .22, marker=mk, ms=7, color=col,
                    mfc='white' if fc == 'none' else col, mew=1.6, ls='none', zorder=3)
    for j, (m, lab, col, mk, fc) in enumerate(modes):
        tot = sum(R[(s, m)]['delivered'] for s in seeds)
        ax.plot([], [], marker=mk, ms=7, color=col, mfc='white' if fc == 'none' else col, mew=1.6, ls='none', label=f'{lab}（合计 {tot} 件）')
    ax.plot([], [], marker='|', ms=12, mew=1.2, color=INK2, ls='none', label=f'参考上限（合计 {sum(R[(s, "plugin")]["reference_upper"] for s in seeds)} 件）')
    ax.set_yticks(range(6), [f'第 {s} 套' + ('†' if s >= 105 else '') for s in seeds])
    ax.invert_yaxis()
    ax.set_xlim(17.4, 21.6); ax.set_xticks(range(18, 22))
    ax.set_xlabel('60 分钟内真实交付的件数')
    ax.legend(loc='upper center', bbox_to_anchor=(.5, 1.2), ncol=2, frameon=False, fontsize=8)
    save(fig, '图7_一小时交付.svg')
    for m, *_ in modes:
        d = [R[(s, m)]['delivered'] for s in seeds]
        print('图7', m, d, '合计', sum(d), '前四套', sum(d[:4]), '大活交付', sum(R[(s, m)]['delivered_by_type']['big'] for s in seeds),
              '机器浪费均值', round(np.mean([R[(s, m)]['machine_wasted_minutes'] for s in seeds]), 1))


# 正文用的其他数字
def numbers():
    zb = sum(r['score'] == 0 for w in W for r in W[w] if r['arm'] == 'B')
    zf = sum(r['score'] == 0 for w in W for r in W[w] if r['arm'] == 'F')
    nb = sum(r['arm'] == 'B' for w in W for r in W[w])
    print(f'0 分场：B {zb}/{nb}，F {zf}/{nb}（三种措辞合计）')
    for a in 'BDEF':
        R = [r for r in W[0] if r['arm'] == a]
        touched = np.mean([sum(u > 0 for u in r['used']) for r in R])
        finished = np.mean([sum(u == c for u, c in zip(r['used'], r['cost'])) for r in R])
        print(f'散度（措辞0，{a}）：碰过 {touched:.2f} 题，做完 {finished:.2f} 题，白花时间占比 {np.mean([r["wasted"] for r in R])*100:.0f}%')
    m, lo, hi, n = diff(T2['off'], 'F', T2['free'], 'B'); print(f'实验二 不思考F − 不限时计时B {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')
    m, lo, hi, n = diff(T2['adaptive'], 'F', T2['fixed'], 'F'); print(f'实验二 分配F − 固定F {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')
    m, lo, hi, n = diff(T2['free_nocharge'], 'B', T2['off'], 'F'); print(f'实验二 不计时B − 不思考F {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')
    m, lo, hi, n = diff(T2['off'], 'B', T2['free'], 'B'); print(f'实验二 不思考B − 不限时计时B {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')
    m, lo, hi, n = diff(T2['off'], 'F', T2['off'], 'B'); print(f'实验二 不思考：F − B {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')

    print('实验四 待办（准确）得分率：' + '，'.join(f'{a} {mean_s(IB0, a)*100:.1f}' for a in
          ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'P', 'program_short', 'program_random', 'score_then_program']))
    print(f'实验四 待办 贪心参照 {np.mean([r["greedy"] for r in IB0 if r["arm"] == "F"])*100:.1f}；0 分场 B {sum(r["score"] == 0 for r in IB0 if r["arm"] == "B")}/300')
    for a, b in [('F', 'B'), ('F', 'C'), ('F', 'program_short'), ('F', 'score_then_program'),
                 ('F', 'E'), ('F', 'P'), ('E', 'D'), ('D', 'B'), ('P', 'E'), ('F', 'G')]:
        m, lo, hi, n = diff(IB0, a, IB0, b); print(f'实验四 待办 {a} − {b} {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')

    for w in range(3):
        print(f'R 组 措辞{w}：D {mean_s(W[w], "D")*100:.1f} R {mean_s(RLW[w], "R")*100:.1f} E {mean_s(W[w], "E")*100:.1f}')
        for x, a, y, b in [(RLW[w], 'R', W[w], 'D'), (W[w], 'E', RLW[w], 'R')]:
            m, lo, hi, n = diff(x, a, y, b); print(f'  {a} − {b} {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')
    sd = lambda rows, arm: seed_means(rows, arm)
    for name, pa, pb in [('R − D', lambda w: sd(RLW[w], 'R'), lambda w: sd(W[w], 'D')), ('E − R', lambda w: sd(W[w], 'E'), lambda w: sd(RLW[w], 'R'))]:
        xs = [pa(w) for w in range(3)]; ys = [pb(w) for w in range(3)]
        ss = sorted(set.intersection(*[set(x) & set(y) for x, y in zip(xs, ys)]))
        d = np.array([np.mean([xs[w][s] - ys[w][s] for w in range(3)]) for s in ss])
        g = np.random.default_rng(20261223); boot = d[g.integers(0, len(d), (20000, len(d)))].mean(1)
        print(f'R 组 三种措辞合并 {name} {d.mean()*100:+.1f} [{np.quantile(boot, .025)*100:+.1f},{np.quantile(boot, .975)*100:+.1f}]')

    for c in [None, 'simple', 'setup', 'scrap']:
        rows = MC10 if c is None else [r for r in MC10 if r['constraint'] == c]
        print(f'实验三 机床10件 {c or "平均"}：' + '，'.join(f'{a} {mean_s(rows, a)*100:.1f}' for a in 'BDEFP'))
        for a, b in ([('F', 'E'), ('F', 'P'), ('F', 'B'), ('E', 'D'), ('D', 'B')] if c is None else [('F', 'E'), ('E', 'D'), ('D', 'B')]):
            m, lo, hi, n = diff(rows, a, rows, b); print(f'  {a} − {b} {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')

    print('实验四 待办（误差50%）得分率：' + '，'.join(f'{a} {mean_s(IB50, a)*100:.1f}' for a in
          ['B', 'E', 'F', 'P', 'program_short', 'program_random', 'score_then_program']) + f'；贪心参照 {np.mean([r["greedy"] for r in IB50 if r["arm"] == "F"])*100:.1f}')
    for a, b in [('F', 'B'), ('F', 'program_short'), ('F', 'score_then_program'), ('F', 'E'), ('F', 'P')]:
        m, lo, hi, n = diff(IB50, a, IB50, b); print(f'实验四 待办误差 {a} − {b} {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')
    for a in ['B', 'E', 'F', 'P', 'program_short', 'program_random', 'score_then_program']:
        m, lo, hi, n = diff(IB50, a, IB0, a); print(f'实验四 待办 {a} 误差 − 准确 {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')

    S30 = {r['seed'] for r in MC50}; M30 = [r for r in MC10 if r['seed'] in S30]
    print('实验三 机床误差50%：' + '，'.join(f'{a} {mean_s(MC50, a)*100:.1f}（同30套无误差 {mean_s(M30, a)*100:.1f}）' for a in 'BEF'))
    for a, b in [('F', 'B'), ('F', 'E')]:
        m, lo, hi, n = diff(MC50, a, MC50, b); print(f'  机床误差 {a} − {b} {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')
    for a in 'BEF':
        m, lo, hi, n = diff(MC50, a, M30, a); print(f'  机床 {a} 误差 − 准确（同30套） {m*100:+.1f} [{lo*100:+.1f},{hi*100:+.1f}]')


if __name__ == '__main__':
    fig_example(); fig_plugin(); fig_levels(); fig_probe(); fig_robust(); fig_think(); fig_hour(); numbers()
