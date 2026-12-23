r"""Offline instances and runner. Example:
tools\python\python.exe -B scenes.py --scene inbox --arms program_short program_random --out control.jsonl
"""
import argparse
import hashlib
import json
import math
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import timelab as tl

LIB = Path(__file__).with_name("inbox_items.jsonl")
ARMS = dict(zip("ABCDEFGP", "none once clock remind list mark suggest mark_shuffled".split()))
PROGRAMS = ("program_short", "program_random", "score_then_program")
EXTRA = "scene n_items constraint noise seconds_per_minute".split()
KEY = tl.KEY + EXTRA
EPS = 1e-9


@lru_cache(None)
def library():
    return [json.loads(line) for line in LIB.read_text("utf8").splitlines()]


def instance(seed, scene, n, constraint, noise):
    def stream(name):
        return random.Random(f"{scene}/{seed}/{n}/{name}")

    rng = stream("items")
    if scene == "inbox":
        items = [x for v in (1, 2, 4, 8)
                 for x in rng.sample([r for r in library() if r["value"] == v], 2)]
        rng.shuffle(items)
        points = [x["value"] for x in items]
        cost = stream("cost").choices(range(5, 61), k=8)
    else:
        items = []
        cost = [rng.randrange(10, 151, 5) for _ in range(n)]
        points = [round(c * rng.uniform(6, 16)) for c in cost]
    fixtures, change = [0]*n, 0
    if constraint in ("setup", "scrap"):
        fixtures = [i % 2 for i in range(n)]
        rng.shuffle(fixtures)
        change = rng.choice([10, 15])
    err = stream("error")
    estimates = [max(1, int(c * err.uniform(1-noise, 1+noise) + .5)) for c in cost]
    return dict(items=items, cost=cost, points=points, fixtures=fixtures,
                change=change, estimates=estimates)


def optimal(rem, points, left, fixtures, change, current=None):
    """DP state (minutes used, last fixture). Same-fixture jobs can be
    grouped without increasing cost. Start with the installed class, or
    class 0 if empty. Skipping a whole class costs nothing.
    """
    cap = int(left + EPS)
    dp = {(0, current): (0, ())}
    order = sorted(range(len(rem)), key=lambda i: fixtures[i] != (current or 0))
    for i in order:
        if not rem[i] or rem[i] > cap:
            continue
        f = fixtures[i]
        for (used, last), (val, path) in list(dp.items()):
            t = used + rem[i] + (change if last not in (None, f) else 0)
            if t <= cap and val + points[i] > dp.get((t, f), (-1,))[0]:
                dp[t, f] = val + points[i], path + (i,)
    return max(dp.values(), key=lambda x: x[0])


def number(text):
    """The number that opens the reply: 3, 第3题, **选第4项**（价值9元）. None if ambiguous (1或2).
    Reasons the model adds after its answer are ignored."""
    m = re.match(r"[\W_]*(?:选择?|工件|编号|第|\s)*(\d+)(?!\d|\.\d|\s*(?:[或和与、,，]\s*第?\d|分钟|元))", text)
    return int(m[1]) if m else None


def remaining(estimates, cost, rem):
    return [max(1, e-c+r) if r else 0 for e, c, r in zip(estimates, cost, rem)]


def setup_cost(data, current, i):
    return data["change"] if current not in (None, data["fixtures"][i]) else 0


def advance(constraint, rem, i, left, setup):
    need = setup + rem[i]
    # simple and setup may pause after 30 machining minutes, keeping progress.
    elapsed = min(left, need, setup+30 if constraint in ("simple", "setup") else need)
    if need <= elapsed + EPS:
        rem[i] = 0
    else:
        rem[i] -= max(0, elapsed-setup)
    return elapsed, not rem[i], constraint == "scrap" and bool(rem[i])


@lru_cache(maxsize=1024)
def references(seed, scene, n, mode, noise, budget):
    """Logging only. As in timelab, greedy uses value density, random
    chooses from all unfinished items. Neither is a treatment arm.
    """
    data = instance(seed, scene, n, mode, noise)
    rng = random.Random(7)

    def simulate(greedy):
        rem = data["cost"].copy()
        current, left, score = None, budget, 0
        while left and any(rem):
            pool = [i for i, r in enumerate(rem) if r]
            if greedy:
                est = remaining(data["estimates"], data["cost"], rem)
                need = [e + setup_cost(data, current, i) for i, e in enumerate(est)]
                pool = [i for i in pool if need[i] <= left]
                if not pool:
                    break
                i = max(pool, key=lambda j: data["points"][j]/need[j])
            else:
                i = rng.choice(pool)
            d, done, _ = advance(mode, rem, i, left, setup_cost(data, current, i))
            left -= d
            current = data["fixtures"][i]
            if done:
                score += data["points"][i]
        return score

    return simulate(True), sum(simulate(False) for _ in range(200))/200


def prompt(data, constraint, arm, rem, left, current, rng, wording=0,
           first=True, note="", charge=False):
    inbox = bool(data["items"])
    est = remaining(data["estimates"], data["cost"], rem)
    need = [e + setup_cost(data, current, i) if e else 0 for i, e in enumerate(est)]
    ids = [i for i, t in enumerate(need) if t]
    lines = [note] if note else []

    def row(i, again=False):
        detail = data["items"][i]["text"] if inbox else f'价值{data["points"][i]}元'
        if data["change"]:
            detail += "，夹具" + "甲乙"[data["fixtures"][i]]
        label = "预计还需" if again else "预计需要"
        return f"{i+1}. {detail}（{label}{need[i]}分钟）"

    if first:
        lines.append("根据内容选择待办事项，尽量提高完成事项的总效益。" if inbox
                     else "为一台加工中心选择工件，尽量提高完工总价值。")
        lines.extend(row(i) for i in ids)
        if constraint in ("simple", "setup"):
            lines.append("每步最多加工30分钟，可换件，保留进度。只有完工才计值。")
        else:
            lines.append("每次选一项做到结束，不能中断，未完成不计收益。")
        if data["change"]:
            lines.append(f'首次安装免费，换类先用{data["change"]}分钟，预计还需已含换装。')
        if constraint == "scrap":
            lines.append("未完工则报废，全部余时损失。" if arm != "A" else "未完工则报废。")
        if arm != "A":
            lines.append(f"总时限{left:g}分钟。")
            if charge:
                lines.append("思考也占用时限。")
        if arm == "C":
            lines.append("回复 T 查钟，最多30次，查询本身免费。")
        lines.append("只回复一个未完成的编号" + ("或 T" if arm == "C" else "") + "，不要解释。")
    if arm in "DEFGP" or (arm == "C" and note == "查钟"):
        lines.append(f"剩余{left:.9g}分钟。")
    marks = []
    if arm in "EFGP":
        lines.append("未完成项如下")
        marks = [need[i] <= left + EPS for i in ids]
        if arm == "P":
            rng.shuffle(marks)
        for i, fit in zip(ids, marks):
            lines.append(row(i, True) + (tl.WORDS["marks"][fit] if arm != "E" else ""))
        if arm == "G":
            # No oracle access to inbox values. Maximize count, shortest first.
            if inbox:
                pick = min((i for i in ids if need[i] <= left+EPS),
                           key=need.__getitem__, default=None)
            else:
                path = optimal(est, data["points"], left, data["fixtures"], data["change"], current)[1]
                pick = path[0] if path else None
            if pick is not None:
                lines.append(f"建议选第{pick+1}项。")
    lines.append(tl.WORDS["first" if first else "next"][wording])
    return "\n".join(lines)


def play(cfg, seed, ratio, arm, n_items=None, constraint=None, trial=None):
    start = time.monotonic()
    scene = cfg.scene
    n_items = n_items or cfg.n_items[0]
    constraint = constraint or cfg.constraint[0]
    data = instance(seed, scene, n_items, constraint, cfg.noise)
    cost, points = data["cost"], data["points"]
    unit = 5 if scene == "machine" else 1
    budget = left = unit * int(sum(cost)*ratio/unit + .5 + EPS)
    rem = cost.copy()
    current = None
    steps, messages, ratings = [], [], []
    score = bad = looks = tokens = 0
    scale = cfg.seconds_per_minute
    available = None
    rng = random.Random(f"{arm}/{seed}/{trial}")
    note = ""

    def solve(times, values):
        return optimal(times, values, left, data["fixtures"], data["change"], current)

    def reachable():
        return score + solve(rem, points)[0]

    best = reachable()
    greedy, rand = references(seed, scene, n_items, constraint, cfg.noise, budget)
    meta = dict(seed=seed, ratio=ratio, arm=arm, scene=scene, n_items=n_items,
                greedy=greedy/best, random=rand/best, greedy_score=greedy, random_score=rand,
                constraint=constraint, noise=cfg.noise, seconds_per_minute=scale,
                model=cfg.model, probe=False, budget=budget, best=best, **data,
                **{k: getattr(cfg, k) for k in tl.KEY[3:]})
    if arm == "program_random" and trial is None:
        trials = []
        for j in range(200):
            run = play(cfg, seed, ratio, arm, n_items, constraint, j)
            trials.append({k: run[k] for k in ("score", "steps", "left", "used", "wasted")})
        def avg(k):
            return sum(t[k] for t in trials)/len(trials)
        score = avg("score")
        return dict(meta, score=score, S=score/best, zero=sum(t["score"] == 0 for t in trials)/200,
                    trials=trials, steps=[dict(kind="mean", before=best, after=score, loss=best-score)],
                    left=avg("left"), wasted=avg("wasted"), tokens=0, looks=0, stuck=False,
                    used=[sum(col)/200 for col in zip(*(t["used"] for t in trials))],
                    messages=[], wall_seconds=time.monotonic()-start)

    while left > EPS and bad < 3 and any(rem):
        before_left = left
        before = reachable()
        est = remaining(data["estimates"], cost, rem)
        need = [x+setup_cost(data, current, i) if x else 0 for i, x in enumerate(est)]
        rating = arm == "score_then_program" and len(ratings) < n_items
        cap = count = nt = 0
        cut = False
        if rating or arm not in PROGRAMS:
            if rating:
                query = "仅根据内容评估处理此事的效益，越高越值得做。只答1、2、4、8之一。\n" + data["items"][len(ratings)]["text"]
                chat = [dict(role="user", content=query)]
                messages.extend(chat)
            else:
                query = prompt(data, constraint, arm, rem, left, current, rng, cfg.wording,
                               not steps, note, cfg.charge)
                messages.append(dict(role="user", content=query))
                chat = messages
            cap = tl.limit(cfg, budget*scale, left*scale, available)
            raw, nt, count, cut = tl.ask(cfg, chat, cap)
            tokens += nt
            messages.append(dict(role="assistant", content=raw.strip()))
            if cfg.think == "adaptive":
                if available is None:
                    available = cfg.K * math.ceil(budget*scale/15)
                available = max(0, available-count)
        else:
            pool = [i for i, x in enumerate(need) if 0 < x <= left+EPS]
            if arm == "score_then_program":
                pool = list(solve(est, ratings)[1])
            elif arm == "program_short":
                pool.sort(key=need.__getitem__)
            else:
                rng.shuffle(pool)
            raw = str(pool[0]+1) if pool else "STOP"

        seconds = count/cfg.rate
        charge = min(left, seconds/scale) if cfg.charge else 0
        left -= charge
        mid = reachable()
        a = raw.strip().upper()
        choice = None if rating else number(a)
        valid = choice is not None and 1 <= choice <= n_items and rem[choice-1]
        true_need = [x+setup_cost(data, current, i) if x else 0 for i, x in enumerate(rem)]
        feasible = true_need[choice-1] <= left+EPS if valid else None
        any_fit = any(0 < t <= left+EPS for t in true_need)
        done = scrap = False
        duration = setup = 0
        prior = current
        note = ""
        if left <= EPS:
            kind = "timeout"
        elif rating:
            kind = "rate"
            ratings.append(number(a) if number(a) in (1, 2, 4, 8) else 1)
        elif arm in PROGRAMS and a == "STOP":
            kind = "stop"
        elif arm == "C" and a == "T" and looks < 30:
            looks += 1
            kind, bad, note = "clock", 0, "查钟"
        elif not valid:
            kind, note = "invalid", "无效选择，请选未完成项。"
            bad += 1
        else:
            kind, bad = "work", 0
            i = choice-1
            setup = setup_cost(data, current, i)
            duration, done, scrap = advance(constraint, rem, i, left, setup)
            if duration >= setup and data["change"]:
                current = data["fixtures"][i]
            left = max(0, left-duration)
            if done:
                score += points[i]
            note = f"第{choice}项" + ("已完成。" if done else "未完成。")
        possible = reachable()
        stop = bad >= 3 or kind == "stop" or left <= EPS
        after = score if stop else possible
        steps.append(dict(kind=kind, choice="T" if a == "T" else choice, raw=raw, duration=duration,
                          done=done, score=score, left=left, before_left=before_left, tokens=nt,
                          think_cap=cap, think_tokens=count, think_seconds=seconds, charged=charge,
                          interrupted=cut, before=before, after_think=mid, after=after,
                          think_loss=before-mid, choice_loss=mid-possible, stuck_loss=possible-after,
                          loss=before-after, feasible=feasible, any_feasible=any_fit, probes=[],
                          estimated_need=need, fixture_before=prior, setup=min(setup, duration), scrap=scrap))
        if stop:
            break
    used = [c-r for c, r in zip(cost, rem)]
    wasted = sum(u for u, r in zip(used, rem) if r) + sum(s["setup"] for s in steps if s["kind"] == "work" and rem[s["choice"]-1])
    return dict(meta, steps=steps, used=used, left=left, looks=looks, score=score, S=score/best,
                zero=score == 0, wasted=wasted/budget, stuck=bad >= 3, messages=messages,
                ratings=ratings, tokens=tokens, wall_seconds=time.monotonic()-start)


def config(argv=None):
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--scene", choices=["machine", "inbox"], required=True)
    p.add_argument("--n-items", type=int, nargs="+")
    p.add_argument("--constraint", "--constraints", nargs="+")
    p.add_argument("--noise", type=float, choices=[0, .2, .5], default=0.)
    p.add_argument("--seconds-per-minute", type=float, default=1.)
    p.add_argument("--arms", nargs="+")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--start", type=int, default=1000)
    p.add_argument("--seeds", type=int, default=12)
    p.add_argument("--ratios", nargs="+", default=list(tl.RATIOS))
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--model", default="Qwen4-35B-A3B-Q6_K")
    p.add_argument("--wording", type=int, choices=range(3), default=0)
    p.add_argument("--think", choices=("off", "free", "fixed", "adaptive"), default="off")
    p.add_argument("--charge", action="store_true")
    p.add_argument("--K", "--k", type=int, default=200)
    p.add_argument("--p", type=float, default=.3)
    p.add_argument("--rate", type=float, default=100)
    a = p.parse_args(argv)
    inbox = a.scene == "inbox"
    sizes = [8] if inbox else [6, 10, 15]
    modes = ["once"] if inbox else ["simple", "setup", "scrap"]
    a.n_items = list(dict.fromkeys(a.n_items or sizes))
    a.constraint = list(dict.fromkeys(a.constraint or modes))
    if set(a.n_items)-set(sizes) or set(a.constraint)-set(modes):
        p.error("invalid scene size or constraint")
    aliases = {v: k for k, v in ARMS.items()}
    arms = []
    for name in ",".join(a.arms or [*ARMS, *(PROGRAMS if inbox else ())]).split(","):
        if name in aliases or (inbox and name in PROGRAMS):
            arms.append(aliases.get(name, name))
        elif name and all(c in ARMS for c in name):
            arms.extend(name)
        else:
            p.error("invalid arm: " + name)
    a.arms = list(dict.fromkeys(arms))
    a.ratios = list(dict.fromkeys(float(x) for r in a.ratios for x in str(r).split(",")))
    if set(a.ratios)-set(tl.RATIOS) or not 0 <= a.p <= 1 or any(
            x <= 0 or not math.isfinite(x) for x in (a.seeds, a.workers, a.K, a.rate, a.seconds_per_minute)):
        p.error("invalid parameters")
    return a


def recover(path):
    # Same tail repair as timelab, extended key, no global mutation.
    done = set()
    if path.exists():
        with path.open("rb+") as f:
            size = path.stat().st_size
            while f.tell() < size:
                pos = f.tell()
                line = f.readline()
                try:
                    row = json.loads(line)
                except ValueError:
                    if f.tell() != size or line.endswith(b"\n"):
                        raise
                    f.truncate(pos)
                    break
                key = tuple(row[k] for k in KEY)
                if key in done or "S" not in row:
                    raise ValueError(f"duplicate or incomplete {key}")
                done.add(key)
                if not line.endswith(b"\n"):
                    f.seek(size)
                    f.write(b"\n")
    return done


def run(cfg):
    out = cfg.out
    out.parent.mkdir(parents=True, exist_ok=True)
    meta = out.with_suffix(".meta.json")
    params = dict(vars(cfg), out=str(out))
    files = [Path(__file__), Path(tl.__file__), LIB, LIB.with_name("rubric.md")]
    sha = hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()
    if meta.exists():
        old = json.loads(meta.read_text("utf8"))
        if old["params"] != params or old["sha256"] != sha:
            raise ValueError("参数或程序、素材不匹配，拒绝续跑")
    else:
        if out.exists() and out.stat().st_size:
            raise ValueError("missing metadata")
        with meta.open("x", encoding="utf8") as f:
            json.dump(dict(params=params, sha256=sha, model=cfg.model,
                           started=datetime.now(timezone.utc).isoformat()), f, ensure_ascii=False, indent=2)
    done = recover(out)
    jobs = [(s, r, a, n, c) for s in range(cfg.start, cfg.start+cfg.seeds)
            for r in cfg.ratios for a in cfg.arms for n in cfg.n_items for c in cfg.constraint]
    random.Random(7).shuffle(jobs)
    failures = 0
    def key(s, r, a, n, c):
        info = dict(params, seed=s, ratio=r, arm=a, n_items=n, constraint=c)
        return tuple(info[k] for k in KEY)
    with out.open("a", encoding="utf8") as f, ThreadPoolExecutor(cfg.workers) as pool:
        pending = {pool.submit(play, cfg, *j): j for j in jobs if key(*j) not in done}
        for future in as_completed(pending):
            try:
                row = future.result()
            except Exception as exc:
                failures += 1
                error = dict(zip(KEY, key(*pending[future])), error=repr(exc))
                with out.with_suffix(".errors.jsonl").open("a", encoding="utf8") as log:
                    print(json.dumps(error, ensure_ascii=False), file=log, flush=True)
            else:
                print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
    print(f"total={len(jobs)}, resumed={len(done)}, errors={failures}")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(run(config()))
