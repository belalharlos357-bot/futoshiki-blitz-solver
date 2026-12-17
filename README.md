# Futoshiki Blitz Solver

[![make.fun · Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/belalharlos357-bot/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/belalharlos357-bot/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

比赛链接：https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

## 说明

Python 程序，入口 `main.py`。读 `/input/<id>.in` 的一批 Futoshiki 题目（T 组，N=4..8，含不等式约束），把唯一解逐行写到 `/output/<id>.out`；无 `/input` 时走 stdin/stdout 便于本地检查。

位掩码域 + 队列传播：单值格从同行同列 peer 中删值，不等式按 min/max 边界收紧两端域；传播不动点后用 MRV（最小域优先）回溯搜索。N=4..8 的行/列/peer 表预计算缓存。

验证：公开 sample 逐字节一致；208 题盲测（22 组）漏题 0，最慢一组约 412ms（1.9s cap 的 21.7%）。
