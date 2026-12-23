"""Paired seed-level analysis. Only standard library dependencies."""
import argparse
import itertools
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist, mean, stdev

PAIRS = ("FE", "DB", "BA", "CB", "ED", "GF")
LEVELS = (.25, .4, .55)
LEGACY = dict(none="A", once="B", clock="C", remind="D", mark="F")
N = 10000


def avg(values):
    values = list(values)
    return mean(values) if values else None


def describe(rows):
    steps = [s for r in rows for s in r.get("steps", [])]
    picks = [s for s in steps if s["kind"] == "work" and s["any_feasible"]]
    probes = [s["probes"] for s in steps if s.get("probes")]
    correct = [s for s in picks if s.get("probes") and s["probes"][1]["correct"]]
    return dict(n=len(rows), S=mean(r["S"] for r in rows), zero=sum(r["score"] == 0 for r in rows),
                infeasible=avg(not s["feasible"] for s in picks), eligible=len(picks),
                wasted=mean(r["wasted"] for r in rows), tokens=mean(r["tokens"] for r in rows),
                stuck=sum(r["stuck"] for r in rows), probes=len(probes),
                time_acc=avg(q[0]["correct"] for q in probes), set_acc=avg(q[1]["correct"] for q in probes),
                correct_n=len(correct), wrong_after_correct=avg(not s["feasible"] for s in correct))


def inference(ds):
    if not ds:
        return dict(delta=None, ci=None, p=None)
    rng = random.Random(73)
    n = len(ds)
    boot = sorted(sum(rng.choices(ds, k=n))/n for _ in range(N))
    target = abs(math.fsum(ds)) - 1e-12
    nz = [x for x in ds if x]
    if len(nz) <= 14:
        signs = itertools.product((-1, 1), repeat=len(nz))
        hit = sum(abs(math.fsum(x*y for x, y in zip(nz, sign))) >= target for sign in signs)
        p = hit / 2**len(nz)
    else:
        hit = sum(abs(math.fsum(x if rng.getrandbits(1) else -x for x in nz)) >= target for _ in range(N))
        p = (hit+1)/(N+1)
    return dict(delta=mean(ds), ci=[boot[249], boot[9749]], p=p)


def power(ds):
    if len(ds) < 2:
        return None
    z = NormalDist().inv_cdf(1-.05/6) + NormalDist().inv_cdf(.8)
    scale = z*stdev(ds)
    sizes = {str(d): max(2, math.ceil((scale/d)**2)) for d in (.02, .05, .1)}
    return dict(sd=stdev(ds), mde=scale/math.sqrt(len(ds)), seeds=sizes,
                questions={d: 6*n for d, n in sizes.items()})


def compare(rows, levels, estimate=False):
    by = {(r["seed"], r["ratio"], r["arm"]): r["S"] for r in rows}
    if len(by) != len(rows):
        raise ValueError("重复的 seed、预算比例与组别")
    seeds = sorted({r["seed"] for r in rows})
    result = {}
    for i, pair in enumerate(PAIRS):
        a, b = pair
        missing, ds = [], []
        for s in seeds:
            if all((s, l, arm) in by for l in levels for arm in pair):
                ds.append(mean(by[s, l, a]-by[s, l, b] for l in levels))
            else:
                missing.append(s)
        result[pair] = dict(n=len(ds), missing=missing, primary=i < 3, holm=None,
                            **inference(ds))
        if estimate and i < 3:
            result[pair]["power"] = power(ds)
    high = 0
    for j, pair in enumerate(sorted(PAIRS[:3], key=lambda k: result[k]["p"] if result[k]["n"] else 2)):
        r = result[pair]
        if r["n"]:
            high = max(high, min(1, (3-j)*r["p"]))
            r["holm"] = high
    return result


def load(paths, estimate):
    groups = defaultdict(list)
    for path in paths:
        with path.open(encoding="utf-8-sig") as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                if "S" not in r:
                    r["S"] = r["ratio"]
                    r["ratio"] = {"tight": .25, "loose": .55, "medium": .4}[r["level"]]
                    r["arm"] = LEGACY[r["arm"]]
                    r["legacy"] = True
                keys = "legacy model wording think charge K p rate".split()
                label = " ".join(f"{k}={r[k]}" for k in keys if k in r)
                groups[label or "default"].append(r)
    if not groups:
        raise ValueError("没有场次")
    report = {}
    for label, rows in groups.items():
        levels = sorted({r["ratio"] for r in rows}) if estimate else LEVELS
        cells = defaultdict(list)
        for r in rows:
            cells[f'{r["arm"]} {r["ratio"]}'].append(r)
        stats = {k: describe(v) for k, v in sorted(cells.items())}
        tests = {"平均": compare(rows, levels, estimate)}
        tests.update({str(l): compare(rows, [l], estimate) for l in levels})
        report[label] = dict(levels=levels, groups=stats, tests=tests)
    return report


def fmt(x):
    return "—" if x is None else f"{x:.5g}"


def markdown(report):
    lines = ["# 限时考试", "不可行率只计有题可完成时的有效选题。答对后误选率限于其中第二问答对的步。"
             "无效投入为未完成题用时占预算的比例。token 为场均生成量，含探针。破折号表示无数据。",
             "每个面板对三项主要比较作 Holm 校正。区间按 seed 重抽 10000 次，双侧符号翻转在非零差超过14个时抽样10000次。",
             "功效按双侧 Bonferroni、80% 把握度和配对差标准差作正态近似。每个 seed 对应一套六题。"
             "预实验 mark 近似映射为 F，缺少 E 时无法估计 F−E。"]
    for label, block in report.items():
        lines.extend([f"\n## {label}", f"平均所用预算比例为 {block['levels']}。",
                      "\n组与比例|场数|S|零分|不可行率|有效步|无效投入|token|stuck|探针次数|时间正确率|集合正确率|答对步|答对后误选率",
                      "|".join(["---"]*14)])
        for k, row in block["groups"].items():
            lines.append("|".join([k, *map(fmt, row.values())]))
        for level, tests in block["tests"].items():
            lines.extend([f"\n### {level}", "\n比较|性质|完整配对|缺失数|ΔS|95% 区间|p|Holm|80% 最小可检差|检测 0.02 / 0.05 / 0.10 所需套数（题数）",
                          "|".join(["---"]*10)])
            missing = []
            for pair, r in tests.items():
                ci = ", ".join(map(fmt, r["ci"])) if r["ci"] else "—"
                power_data = r.get("power") or {}
                sizes = " / ".join(f"{n}（{6*n}）" for n in power_data.get("seeds", {}).values())
                lines.append("|".join([pair[0]+"−"+pair[1], "主要" if r["primary"] else "探索性",
                                       str(r["n"]), str(len(r["missing"])), fmt(r["delta"]), ci,
                                       fmt(r["p"]), fmt(r["holm"]), fmt(power_data.get("mde")), sizes or "—"]))
                if r["missing"]:
                    missing.append(f"- {pair} 缺配对 seed 为 " + ", ".join(map(str, r["missing"])))
            lines.extend(["", *missing])
    return "\n".join(lines)+"\n"


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="+", type=Path)
    p.add_argument("--power", action="store_true")
    a = p.parse_args(argv)
    report = load(a.files, a.power)
    Path("summary.md").write_text(markdown(report), encoding="utf8")
    Path("summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
