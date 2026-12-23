#!/bin/bash
# 可续跑：已完成的场次会跳过，失败的最多补三轮。
cd "$(dirname "$0")"; export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
M="--model deepseek-v4.1-flash"
go(){ name=$1; shift; for k in 1 2 3; do python gw.py "$@" --out data/$name.jsonl $M >> data/$name.log 2>&1 && break; sleep 20; done; echo "$name exit=$? $(date +%T)" >> data/history.txt; }
mkdir -p data
go exam timelab --start 10000 --seeds 50 --arms BDEF --workers 4 &
go machine scenes --scene machine --start 30000 --seeds 30 --n-items 10 --arms BEF --workers 4 &
wait
go think timelab --start 10000 --seeds 30 --ratios 0.25 0.55 --arms BF --think free --charge --workers 4
