# timesense-experiments

[中文](#中文) | [English](#english)

Code, per-game records and audit scripts for the course paper
《大模型智能体在限时决策中缺的不是时钟，而是任务状态》
(*What LLM agents lack in deadline-constrained decisions is not a clock but the task state*).

The plugin, ported to DeepSeek Harness, is a separate repository:
**[dsh-timesense](https://github.com/RsLuna7/dsh-timesense)**.

---

## 中文

### 一句话

**研究问题：**大模型智能体在限时多任务里做选择时，外围程序（harness）应当给它哪些关于时间的信息？
**主结论：**只报剩余时间的作用不稳定：在主要措辞下几乎没有提升，换一种措辞则有明显提升；而进度清单在三种措辞、两个模型上都有明显提升。所以外围程序应当在**每一步把任务状态重新摆到模型眼前**：还没做完的任务、各还要多久、还来不来得及。这些能算的数由程序算好，模型只负责决定先做哪件。

### 与插件的关系

- 论文实验用的是 **Codex 钩子版**插件，在 `实验/源码/一小时挑战/timesense/`：`core.py` 生成文字，`hook.py` 经 Codex 的 `UserPromptSubmit`、`PostToolUse` 两个钩子以 `additionalContext` 附给模型，`install.py` 写 `hooks.json`（`hooks.example.json` 是装好后的样子）。模拟实验（`timelab.py`、`scenes.py`）则直接在提示里拼出同样的文字。
- **DeepSeek Harness 版**（[dsh-timesense](https://github.com/RsLuna7/dsh-timesense)）是之后的移植，只用真实模型做过少量试用，**论文里的数字不能当作它的效果证据**。两者的实质区别：实验里任务状态由实验程序自动更新；dsh 版要靠模型自己调用工具登记和更新。

### 重算论文数字

不需要大模型，也不需要显卡，普通电脑约 1 分钟。需要 Python 3.10 以上；图中文字用微软雅黑，建议在 Windows 上运行。

```sh
pip install -r requirements.txt
python 重算.py
```

`重算.py` 依次：解压逐场记录（`.jsonl.xz`，解压后约 0.5 GB）；从每一步的选择重新推演每一场，重算满分、得分和用时，与当时的记录逐场比对；重算论文里的比较（按题目配对，95% 自助区间，符号翻转检验）和图；与 `预期输出/` 逐行比对，每一步显示“一致”才算通过。只跑一部分：`python 重算.py 机床 挑战`。每一步的完整结果写在 `重算输出/`。numpy 版本不同时，区间的最后一位可能略有差别；重放核对不受影响。

### 目录

| 位置 | 内容 |
|---|---|
| `重算.py`、`预期输出/` | 一键重算和用来比对的结果 |
| `实验/核算/` | 核算脚本，不引用实验程序，自己另写一遍规则 |
| `实验/本地Qwen/实验一/` | 限时考试，三种问法，12,600 场 |
| `实验/本地Qwen/对照组/` | 只重列题目、不更新进度的 R 组，1,800 场（另有不计入的 q8_0 一批） |
| `实验/本地Qwen/实验二/` | 思考方式的比较；`调参/` 只用来选参数 |
| `实验/本地Qwen/实验三机床/` | 机床排产，4,320 场 |
| `实验/本地Qwen/实验四待办/` | 待办事项，5,400 场 |
| `实验/第二模型/` | DeepSeek 的程序、方案和场次（`data/`） |
| `实验/一小时挑战数据/` | 真实计时一小时，6 套 18 场，含模型的全部操作和交付物 |
| `实验/源码/` | 实验程序：`实验一二/timelab.py`（限时考试）、`实验三四/scenes.py`（机床、待办）、`一小时挑战/`（含插件 `timesense/`） |
| `实验/*_protocol.md`、`实验/本地Qwen/protocol.md` | 开跑前写定的方案，以及之后每一次改动和原因 |
| `论文/正文/图/画图.py` | 生成论文的图和正文引用的数字 |

逐场记录每行是一场，包含题目、完整对话、每一步的选择、剩余时间和得分；旁边的 `.meta.json` 有当时的全部参数和程序指纹（SHA-256）。常用字段：`seed` 题号，`ratio` 时间松紧，`arm` 组，`wording` 问法，`score` 得分，`best` 本题最高可能得分，`S = score / best`。

组别：A 不提时间，B 只说总时间，C 可查时钟，D 每步报剩余时间，R 每步重列题目，E 每步更新任务清单，F 再标出来得及或来不及（即插件），G 直接给建议（只作参照），P 标记打乱的对照；`program_short`、`program_random`、`score_then_program` 是程序对照（见 `实验/实验三四_设计说明.md`）。

### 没有放进仓库的数据

按方案不计入结果的场次不收录，唯一例外是 `relist_w0_q8不计入`（模型服务参数变过的一批，只用来检查影响大小）。未收录的有：出错后用同一题重跑的场次的出错记录；试跑题和练习种子；实验三被误启动约 3 分钟误跑的 29 场；待办无误差在 KV 缓存 q8_0 上跑的约 1,150 场；一小时挑战重复启动的一场。经过见各 protocol。

### 重新做实验

需要一个兼容 OpenAI 接口的模型服务。论文用的是 llama.cpp（build 13045）加 Qwen4-35B-A3B 的 Q6_K 量化版，显卡为 RTX PRO 6000（96 GB）：

```sh
llama-server -m Qwen4-35B-A3B-Q6_K.gguf --alias Qwen4-35B-A3B-Q6_K -ngl 999 -fa on -np 8 --kv-unified -c 262144 -b 4096 -ub 2048 -ctk f16 -ctv f16 --ctx-checkpoints 4 --jinja --port 8080
```

在 `实验/源码/实验一二/` 里：

```sh
python timelab.py --out w0.jsonl --start 10000 --seeds 200 --wording 0
python timelab_含R组.py --out relist.jsonl --start 10000 --seeds 200 --wording 0 --arms R
python timelab.py --out free.jsonl --start 20000 --seeds 100 --ratios .25 .55 --arms BDEF --think free --charge
```

在 `实验/源码/实验三四/` 里：

```sh
python scenes.py --scene machine --n-items 10 --arms B D E F P --out machine.jsonl --start 30000 --seeds 60
python scenes.py --scene inbox --out inbox.jsonl --start 40000 --seeds 100
```

DeepSeek 的场次用 `实验/第二模型/gw.py` 把同一套程序接到 OpenAI 兼容接口（地址用环境变量 `GW_URL` 指定），命令见 `实验/第二模型/run.sh`。

温度为 0，但同时处理的请求数不同，个别回答仍可能与记录不一样。

> **一小时挑战请在虚拟机里运行。**它让模型在电脑上真的执行命令。Codex 的沙箱限制写文件，但拦不住模型结束别的程序；正式实验里就发生过一次，经过写在 `实验/一小时挑战_protocol.md`。程序入口是 `实验/源码/一小时挑战/challenge/run.py`，需要 Codex 0.175.0，并把 Python 放在 `实验/源码/一小时挑战/tools/python/`。

### 隐私

挑战记录里的用户名和无关项目的路径换成了 `user`、`其他项目`、`其他程序`；DeepSeek 记录里的模型名去掉了网关前缀，统一记为 `deepseek-v4.1-flash`。其他内容未改。仓库里不含密钥、模型权重或 `.env`。

### 许可

MIT，见 [LICENSE](LICENSE)。代码在 AI 辅助下编写，详见论文附录。

---

## English

### In one sentence

**Question:** when an LLM agent chooses among tasks under a deadline, what time information should its harness give it?
**Answer:** the effect of reporting the remaining time is unstable: almost no gain under the main wording, a clear gain under another, whereas the progress list gave a clear gain under all three wordings and both models. So the harness should **put the task state back in front of the model at every step**: the unfinished tasks, how long each still needs, and whether each still fits. The program does the arithmetic; the model only decides what to do first.

### Relation to the plugin

The paper's experiments used the **Codex hook version** in `实验/源码/一小时挑战/timesense/` (`UserPromptSubmit` and `PostToolUse` hooks returning `additionalContext`; `hooks.example.json` shows an installed `hooks.json`). The simulated experiments build the same text into the prompt. The **DeepSeek Harness port** ([dsh-timesense](https://github.com/RsLuna7/dsh-timesense)) came later and has had only a few trial runs with a real model; **the paper's numbers are not evidence for it**. In the experiments the harness updated the task state itself; in the port the model must register and update tasks through tools.

### Reproduce the numbers

No model or GPU needed; about a minute on an ordinary computer. Python ≥ 3.10.

```sh
pip install -r requirements.txt
python 重算.py
```

It decompresses the per-game records (`.jsonl.xz`), replays every game from its step log and checks it against the record, recomputes every comparison and figure in the paper, and diffs each output against `预期输出/`. Every step must report 一致 (identical).

### Layout

`实验/源码/` experiment programs (including the Codex hook plugin); `实验/核算/` independent audit scripts; `实验/本地Qwen/`, `实验/第二模型/data/`, `实验/一小时挑战数据/` per-game records for Qwen, DeepSeek and the one-hour runs; `实验/*protocol.md` pre-registered protocols with every later change; `论文/正文/图/画图.py` figures and cited numbers.

Groups: A no time; B total time only; C can check the clock; D remaining time each step; R relists the original tasks each step; E updated task list each step; F plus fits / does-not-fit marks (the plugin); G direct suggestion (reference only); P shuffled marks (placebo).

**Run the one-hour challenge only in a virtual machine:** the model executes real commands, and the Codex sandbox does not stop it from killing other processes.

### Privacy

User names and unrelated project paths in the challenge logs were replaced with placeholders, and the gateway prefix was removed from the DeepSeek model id (`deepseek-v4.1-flash`). No keys, model weights or `.env` files are included.

### License

MIT, see [LICENSE](LICENSE).
