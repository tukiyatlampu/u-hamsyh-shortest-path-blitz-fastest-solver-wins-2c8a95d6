[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/tukiyatlampu/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/tukiyatlampu/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz — Fastest Exact Solver

Exact directed shortest paths for up to 25,000 nodes, 60,000 edges and
50,000 queries, weights 0 to 10^12, answers exact past 2^53. Per the
kit RULES the program reads `/input/<id>.in` and writes
`/output/<id>.out` (stdin/stdout are not used in grading; a stdin
fallback exists only for local sample runs).

## Architecture

Queries are grouped by source so one SSSP run serves every query from
that source, with an early stop the moment all of its targets are
settled. The solver branch is picked from the weight range, all exact:

- no edges — answered from `s == t` alone
- all weights equal — BFS levels, scaled (0 = reachability)
- weights in {0, 1} — 0-1 BFS on a deque
- max weight ≤ 16 — Dial circular buckets (mod maxw + 1)
- a few single-target sources on a big graph — bidirectional Dijkstra
  on a reverse graph
- otherwise — heap Dijkstra

One shared distance array is reused across sources; only touched nodes
are reset, so many-source cases never pay an O(N) refill per source.
Parsing is a single `map(int, data.split())` pass; adjacency is a list
of `(v, w)` tuples. Distances are Python ints end to end.

## Run

```sh
python3 main.py            # grading shape: /input/<id>.in -> /output/<id>.out
python3 test_main.py       # zero-fail QA (kit examples + brute force + perf)
```

## Files

- `main.py` — entrypoint (Python 3.13, standard library only)
- `test_main.py` — QA: 240 random graphs vs Bellman-Ford across every
  solver branch, kit examples, max-shape timing
- `TEST_RESULTS.md` — recorded QA proof
- `LICENSE` — MIT
