[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/ezradesmonds/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/ezradesmonds/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz: Fastest Solver Wins

A fast Python 3.13 single-source shortest path solver for make.fun's
"Shortest Path Blitz: Fastest Solver Wins" bounty ($2 in prizes).

`main.py` reads the case from `/input/<id>.in` and writes one exact answer
per query to `/output/<id>.out`. Input: `N M Q`, then `M` lines `u v w`
(directed edge, `0 <= w <= 10^12`), then `Q` lines `s t`. Each answer is
the exact minimum total weight from `s` to `t`, or `-1` when unreachable
(`s == t` is `0`). Exact Python integers throughout — answers can exceed
2^53.

## How it wins on speed

- **One Dijkstra per distinct source**, not per query: queries are grouped
  by source and every query from a source is answered from that one run,
  stopping as soon as all of that source's targets are settled.
- **Few sources:** fresh `[INF]*n` distance list, binary heap (`heapq`),
  tight hot loop with localised bindings.
- **Many sources** (sources × n > 10^6): timestamped distance/seen arrays
  shared across sources, so the per-source fixed cost is O(targets +
  reach) instead of O(n) — this is what keeps the 458-source edge-graph
  test and the 291-source test fast.
- **Small weights** (max edge weight ≤ 64): Dial's algorithm with
  circular buckets — O(1) amortised queue ops, no tuple allocation per
  relaxation — about 25% faster than the heap on the many-ties test, with
  a scan-budget guard that falls back to the heap if distances grow huge.
- **M == 0:** trivial answers, no graph built.
- **Fast I/O:** whole-file parse with `map(int, data.split())`, answers
  joined once and written as bytes.

## Self-test

```sh
python3 main.py --check   # hand-computed cases + 200 random graphs vs Floyd-Warshall
```

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
