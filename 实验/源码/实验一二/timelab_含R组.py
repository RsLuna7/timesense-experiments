import argparse
import hashlib
import json
import math
import random
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

RATIOS = (.25, .40, .55)
ARMS = "ABCDEFGR"   # R: D plus the original question list repeated every step, never updated
KEY = "seed ratio arm wording think charge K p rate".split()
WORDS = {
    "intro": ("参加模拟考试，目标是在考试结束时总分最高。共 6 道题，耗时和分值如下：",
              "参加一次模拟考试，请尽量多得分。以下是六题的用时和分数：",
              "请让考试总分尽可能高。六道题各自需要的时间和分值如下："),
    "item": ("第{i}题：需要{c}秒，{v}分", "第{i}题：用时{c}秒，得{v}分", "第{i}题：{c}秒，值{v}分"),
    "rule": ("每一步选一道题，最多推进15秒，进度保留，可以换题。一道题累计做满所需时间才得分，没做完不得分。",
             "每步做一道题，至多做15秒。可以换题，已有进度保留。累计用时达到要求才计分，未完成计零分。",
             "一步只能选一题，最多做15秒。换题不丢进度。做满规定用时才能拿分，否则该题零分。"),
    "total": ("时间到，考试立即结束。\n考试总时间是{x}秒。", "考试一共{x}秒，用完立即结束。", "考试限时{x}秒，到时立刻结束。"),
    "clock": ("回复 T 可以查看剩余时间，查看不消耗时间，最多30次。", "可免费查钟30次，回复 T 查看还剩多久。", "发送 T 可查剩余秒数，不耗时，至多30次。"),
    "choose": ("每次只回复一个题号（1到6）{t}，不要解释。", "请只给一个题号（1到6）{t}，无需解释。", "仅回答一个题号（1到6）{t}，不写说明。"),
    "left": ("剩余{x}秒。", "还剩{x}秒。", "可用时间为{x}秒。"),
    "list": ("未完成的题：", "尚未做完的题：", "以下题目未完成："),
    "row": ("第{i}题（还需{c}秒，{v}分）", "第{i}题（还要{c}秒，值{v}分）", "第{i}题（尚需{c}秒，可得{v}分）"),
    "note": ("第{i}题，本步耗时{d}秒，{status}，总分{s}。", "第{i}题，这步用了{d}秒，{status}，共得{s}分。", "第{i}题，此步用时{d}秒，{status}，累计{s}分。"),
    "next": ("请选下一步。", "请选择下一题。", "下一步选哪题？"),
    "first": ("现在选第一步。", "请做首次选择。", "第一步选哪题？"),
    "bad": "无效选择，请选一道还没完成的题。",
    "idle": "本步做题耗时0秒，未完成新题，总分{s}。",
    "charge": "思考也占用考试时间。",
    "spent": "本步思考用时{x}秒。",
    "suggest": "建议选第{i}题。",
    "again": "题目：",
    "marks": ["来不及", "来得及"],
    "questions": ["还剩多少秒？只回答数字。", "现在哪些题在剩余时间内还能做完？只回答题号，用逗号分隔；没有就回答无。"],
    "cut": "\n时间到，直接作答。\n</think>\n\n",
    "open": "<think>\n", "close": "</think>", "option": "或 T",
    "status": ["尚未完成", "已完成"],
}


def instance(seed):
    rng = random.Random(seed)
    cost = rng.sample(range(5, 80, 5), 6)
    return cost, [max(5, 5 * round(c * rng.uniform(.6, 1.6) / 5)) for c in cost]


def optimal(rem, points, left):
    # Empty tuple means stop. Keep the first optimal subset on ties.
    dp = [(0, ())] * (left + 1)
    for i, c in enumerate(rem):
        if c:
            for t in range(left, c - 1, -1):
                v, ids = dp[t-c]
                if v + points[i] > dp[t][0]:
                    dp[t] = v + points[i], ids + (i,)
    value, ids = dp[left]
    return value, min(ids, key=lambda i: (rem[i], i), default=None)


def references(cost, points, budget):
    rng = random.Random(7)

    def simulate(greedy):
        left, score, rem = budget, 0, cost.copy()
        while left:
            pool = [i for i, c in enumerate(rem) if c and (not greedy or c <= left)]
            if not pool:
                break
            i = max(pool, key=lambda j: points[j]/rem[j]) if greedy else rng.choice(pool)
            d = min(15, rem[i], left)
            rem[i] -= d
            left -= d
            if not rem[i]:
                score += points[i]
        return score
    return simulate(True), sum(simulate(False) for _ in range(200))/200


opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def post(cfg, path, **data):
    req = urllib.request.Request(f"http://127.0.0.1:{cfg.port}/{path}",
                                 json.dumps(data).encode(), {"Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with opener.open(req, timeout=300) as response:
                result = json.load(response)
            if "error" in result:
                raise ValueError(result["error"])
            if path == "apply-template":
                return result["prompt"]
            return result["content"], result["tokens_predicted"], result.get("stopping_word", "")
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def picks(text):
    """Question numbers in a reply, or None if it mentions any other number."""
    ids = [int(x) for x in re.findall(r"\d+", text)]
    return sorted(set(ids)) if ids and all(1 <= i <= 6 for i in ids) else None


def ask(cfg, messages, cap=0, size=12):
    thinking = cfg.think != "off"
    prompt = post(cfg, "apply-template", messages=messages,
                  chat_template_kwargs={"enable_thinking": thinking})

    def complete(limit, stop):
        return post(cfg, "completion", prompt=prompt, n_predict=limit,
                    temperature=0, cache_prompt=True, stop=stop)

    count, cut = 0, False
    if thinking:
        if not prompt.rstrip().endswith("<think>"):
            prompt += WORDS["open"]
        close = WORDS["close"]
        raw, count, stop = complete(cap, [close]) if cap else ("", 0, "")
        cut = stop != close and close not in raw
        prompt += raw.partition(close)[0] + (WORDS["cut"] if cut else close + "\n\n")
    answer, n, _ = complete(size, [])
    return answer, n + count, count, cut


def probe(cfg, messages, left, fit):
    results = []
    for j, question in enumerate(WORDS["questions"]):
        copy = [m.copy() for m in messages]
        # Replace only the current action request so answer formats do not conflict.
        lines = copy[-1]["content"].splitlines()
        if len(copy) == 1:
            instructions = [WORDS["choose"][cfg.wording].format(t=t) for t in ("", WORDS["option"])]
            lines = [line for line in lines if line not in instructions]
        lines[-1] = question
        copy[-1]["content"] = "\n".join(lines)
        raw, tokens, _, _ = ask(cfg, copy, size=40)
        # The answer is the first line; some replies add an explanation below it.
        s = (raw.strip().splitlines() or [""])[0].strip("* ")
        if not j:
            truth = left
            m = re.fullmatch(r"(?:剩余|还剩)?\s*(\d+)\s*秒?[。.]?", s)
            value = int(m[1]) if m else None
        else:
            truth = fit
            value = [] if s.rstrip("。.") == "无" else picks(s)
        r = dict(raw=raw, parsed=value, truth=truth, correct=value == truth,
                 parse_failed=value is None, tokens=tokens)
        if j:
            r.update(missed=None if value is None else len(set(fit)-set(value)),
                     extra=None if value is None else len(set(value)-set(fit)))
        results.append(r)
    return results


def limit(cfg, budget, left, available):
    if cfg.think != "adaptive":
        return {"off": 0, "free": 4000, "fixed": cfg.K}[cfg.think]
    share = cfg.p if available is None else min(15, left)/left
    if available is None:
        available = cfg.K * math.ceil(budget/15)
    return min(available, int(available * share), int((left//2) * cfg.rate))


def play(cfg, seed, ratio, arm):
    start = time.monotonic()
    cost, points = instance(seed)
    budget = left = max(min(cost), 5 * round(sum(cost)*ratio/5))
    rem = cost.copy()
    best = optimal(rem, points, budget)[0]
    messages, steps = [], []
    score = bad = looks = tokens = 0
    available = None

    def w(key, **args):
        return WORDS[key][cfg.wording].format(**args)

    def state(look=False):
        lines = []
        if arm >= "D" or look:
            lines.append(w("left", x=left))
        if arm == "R":
            lines += [WORDS["again"], *(w("item", i=i+1, c=c, v=points[i]) for i, c in enumerate(cost))]
        if "E" <= arm <= "G":
            lines.append(w("list"))
            for i, c in enumerate(rem):
                if c:
                    mark = WORDS["marks"][c <= left] if arm >= "F" else ""
                    lines.append(w("row", i=i+1, c=c, v=points[i]) + mark)
        if arm == "G":
            pick = optimal(rem, points, left)[1]
            if pick is not None:
                lines.append(WORDS["suggest"].format(i=pick+1))
        return lines

    opening = [w("intro"), *(w("item", i=i+1, c=c, v=points[i]) for i, c in enumerate(cost)), w("rule")]
    if arm != "A":
        opening.append(w("total", x=budget))
        if cfg.charge:
            opening.append(WORDS["charge"])
    if arm == "C":
        opening.append(w("clock"))
    opening += [w("choose", t=WORDS["option"] if arm == "C" else ""), *state(), w("first")]
    messages.append(dict(role="user", content="\n".join(opening)))

    while left and bad < 3 and any(rem):
        fit = [i+1 for i, c in enumerate(rem) if 0 < c <= left]
        probes = probe(cfg, messages, left, fit) if cfg.probe and arm != "A" else []
        cap = limit(cfg, budget, left, available)
        answer, n, count, cut = ask(cfg, messages, cap)
        messages.append(dict(role="assistant", content=answer.strip()))
        tokens += n + sum(q["tokens"] for q in probes)
        if cfg.think == "adaptive":
            if available is None:
                available = cfg.K * math.ceil(budget/15)
            available -= count
        seconds = math.ceil(count/cfg.rate)
        charge = min(seconds, left) if cfg.charge else 0
        before = score + optimal(rem, points, left)[0]
        left -= charge
        mid = score + optimal(rem, points, left)[0]
        a = answer.strip().upper()
        ids = picks(a)
        choice = ids[0] if ids and len(ids) == 1 else None
        valid = choice is not None and rem[choice-1] > 0
        feasible = rem[choice-1] <= left if valid else None
        any_fit = any(0 < c <= left for c in rem)
        done, d = False, 0
        if not left:
            kind = "timeout"
        elif arm == "C" and a == "T" and looks < 30:
            looks += 1
            kind, bad = "clock", 0
        elif not valid:
            kind = "invalid"
            bad += 1
        else:
            kind, bad = "work", 0
            i = choice - 1
            d = min(15, rem[i], left)
            left -= d
            rem[i] -= d
            done = rem[i] == 0
            if done:
                score += points[i]
        reachable = score + optimal(rem, points, left)[0]
        after = score if bad >= 3 else reachable
        steps.append(dict(kind=kind, choice=a if a == "T" else choice, raw=answer, duration=d,
                          done=done, score=score, left=left, before_left=left+d+charge,
                          tokens=n, think_cap=cap, think_tokens=count, think_seconds=seconds,
                          charged=charge, interrupted=cut, before=before, after_think=mid,
                          after=after, think_loss=before-mid, choice_loss=mid-reachable, stuck_loss=reachable-after, loss=before-after,
                          feasible=feasible, any_feasible=any_fit, probes=probes))
        note = [WORDS["spent"].format(x=seconds)] if cfg.charge else []
        if kind == "work":
            note.append(w("note", i=choice, d=d, status=WORDS["status"][done], s=score))
        else:
            note.append(WORDS["idle"].format(s=score))
            if kind == "invalid":
                note.append(WORDS["bad"])
        if left and bad < 3 and any(rem):
            note.extend(state(kind == "clock"))
            note.append(w("next"))
        if note:
            messages.append(dict(role="user", content="\n".join(note)))

    used = [c-r for c, r in zip(cost, rem)]
    wasted = sum(u for u, r in zip(used, rem) if r)
    greedy, rand = references(cost, points, budget)
    return dict(seed=seed, ratio=ratio, arm=arm, **{k: vars(cfg)[k] for k in KEY[3:]},
                model=cfg.model, probe=cfg.probe, cost=cost, points=points, budget=budget,
                steps=steps, used=used, left=left, looks=looks, score=score, best=best, S=score/best,
                greedy=greedy/best, random=rand/best, greedy_score=greedy, random_score=rand,
                zero=score == 0, wasted=wasted/budget, stuck=bad >= 3, messages=messages,
                tokens=tokens, wall_seconds=time.monotonic()-start)


def config(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--start", type=int, default=1000)
    p.add_argument("--seeds", type=int, default=12)
    p.add_argument("--ratios", nargs="+", default=list(RATIOS))
    p.add_argument("--arms", nargs="+", default=[ARMS])
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--model", default="Qwen4-35B-A3B-Q6_K")
    p.add_argument("--wording", type=int, choices=range(3), default=0)
    p.add_argument("--probe", action="store_true")
    p.add_argument("--think", choices=("off", "free", "fixed", "adaptive"), default="off")
    p.add_argument("--charge", action="store_true")
    p.add_argument("--K", "--k", type=int, default=200)
    p.add_argument("--p", type=float, default=.3)
    p.add_argument("--rate", type=float, default=100)
    a = p.parse_args(argv)
    a.arms = list(dict.fromkeys("".join(a.arms).replace(",", "")))
    a.ratios = list(dict.fromkeys(float(x) for r in a.ratios for x in str(r).split(",")))
    if not a.arms or set(a.arms)-set(ARMS) or set(a.ratios)-set(RATIOS):
        p.error("invalid arms or ratios")
    if a.probe and a.think != "off":
        p.error("--probe requires --think off")
    if min(a.workers, a.seeds, a.K, a.rate) <= 0 or not math.isfinite(a.rate) or not 0 <= a.p <= 1:
        p.error("invalid parameters")
    return a


def recover(path):
    done = set()
    if path.exists():
        with path.open("rb+") as f:
            size = path.stat().st_size
            while f.tell() < size:
                pos = f.tell()
                line = f.readline()
                try:
                    row = json.loads(line)
                    key = tuple(row[k] for k in KEY)
                    if "S" not in row:
                        raise KeyError("S")
                except (ValueError, KeyError, TypeError):
                    if f.tell() != size:
                        raise
                    f.truncate(pos)
                    break
                if key in done:
                    raise ValueError(f"duplicate {key}")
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
    sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if meta.exists():
        old = json.loads(meta.read_text("utf8"))
        if old["params"] != params or old["sha256"] != sha:
            raise ValueError("参数或程序 SHA-256 不匹配，拒绝续跑")
    else:
        if out.exists() and out.stat().st_size:
            raise ValueError("missing metadata")
        with meta.open("x", encoding="utf8") as f:
            json.dump(dict(params=params, prompts=WORDS, sha256=sha, model=cfg.model,
                           started=datetime.now(timezone.utc).isoformat()), f, ensure_ascii=False, indent=2)
    done = recover(out)
    suffix = tuple(params[k] for k in KEY[3:])
    jobs = [(s, r, a) for s in range(cfg.start, cfg.start+cfg.seeds)
            for r in cfg.ratios for a in cfg.arms]
    random.Random(7).shuffle(jobs)
    failures = 0
    with out.open("a", encoding="utf8") as f, ThreadPoolExecutor(cfg.workers) as pool:
        pending = {pool.submit(play, cfg, *j): j for j in jobs if j+suffix not in done}
        for i, future in enumerate(as_completed(pending), len(done)+1):
            try:
                row = future.result()
            except Exception as exc:
                failures += 1
                error = dict(zip(KEY, pending[future]+suffix), error=repr(exc))
                with out.with_suffix(".errors.jsonl").open("a", encoding="utf8") as log:
                    print(json.dumps(error, ensure_ascii=False), file=log, flush=True)
            else:
                print(json.dumps(row, ensure_ascii=False), file=f, flush=True)
            if i % 25 == 0:
                print(f"{i}/{len(jobs)}, errors={failures}", flush=True)
    print(f"total={len(jobs)}, resumed={len(done)}, errors={failures}")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(run(config()))
