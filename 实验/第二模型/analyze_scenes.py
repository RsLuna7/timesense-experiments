"""JSON report. Complete seed pairs across observed ratios, pointwise
bootstrap 95% CIs and two-sided sign flips as in analyze.py.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

from analyze import inference

STRATA = "scene n_items constraint noise model wording think charge K p rate seconds_per_minute".split()
CONTROLS = {"machine": ["E"], "inbox": ["B", "C", "program_short", "score_then_program"]}


def load(paths):
    for path in paths:
        with Path(path).open(encoding="utf8") as f:
            for line in f:
                yield json.loads(line)


def summarize(rows):
    groups = defaultdict(dict)
    for r in rows:
        key = tuple(r[k] for k in STRATA)
        idx = r["seed"], r["ratio"], r["arm"]
        if idx in groups[key]:
            raise ValueError(f"duplicate {key} {idx}")
        steps = (s for t in r.get("trials", [r]) for s in t["steps"] if s["kind"] == "work")
        total = bad = eligible = avoidable = 0
        for s in steps:
            total += 1
            bad += not s["feasible"]
            if s["any_feasible"]:
                eligible += 1
                avoidable += not s["feasible"]
        groups[key][idx] = (r["S"], r["score"], float(r["zero"]), total, bad, eligible, avoidable)
    report, pairs = [], []
    for key, by in sorted(groups.items()):
        fields = dict(zip(STRATA, key))
        ratios = sorted({r for _, r, _ in by})
        arms = sorted({a for _, _, a in by})
        for arm in arms:
            values = [v for (_, _, a), v in by.items() if a == arm]
            S, score, zero, total, bad, eligible, avoidable = zip(*values)
            report.append(dict(fields, arm=arm, n=len(values), S=mean(S), score=mean(score),
                               zero_rate=mean(zero), choices=sum(total), eligible=sum(eligible),
                               infeasible=sum(avoidable)/sum(eligible) if sum(eligible) else None,
                               infeasible_all=sum(bad)/sum(total) if sum(total) else None))
        for control in CONTROLS[key[0]]:
            seeds = sorted({s for s, _, a in by if a in ("F", control)})
            ds, missing = [], []
            for s in seeds:
                if all((s, r, a) in by for r in ratios for a in ("F", control)):
                    ds.append(mean(by[s, r, "F"][0]-by[s, r, control][0] for r in ratios))
                else:
                    missing.append(s)
            stats = inference(ds)
            pairs.append(dict(fields, pair="F-"+control, ratios=ratios, n=len(ds),
                              missing=missing, holm=None, delta=stats["delta"],
                              ci95=stats["ci"], p_raw=stats["p"]))
    for scene in CONTROLS:
        family = sorted((x for x in pairs if x["scene"] == scene),
                        key=lambda x: 2 if x["p_raw"] is None else x["p_raw"])
        high = 0
        for i, x in enumerate(family):
            if x["p_raw"] is not None:
                high = max(high, min(1, (len(family)-i)*x["p_raw"]))
                x["holm"] = high
    return dict(groups=report, paired_S=pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    print(json.dumps(summarize(load(parser.parse_args().paths)), ensure_ascii=False, indent=2))
