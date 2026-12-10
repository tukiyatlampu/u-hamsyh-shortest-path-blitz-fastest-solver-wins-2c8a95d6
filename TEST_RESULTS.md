# Test Results — Shortest Path Blitz

Run 2026-12-10, local Python 3.12.3 (grader: Python 3.13), zero errors.

`python3 test_main.py` — 248 PASS lines, `ALL PASS`:

- 240 random graphs vs an independent Bellman-Ford brute force,
  covering every solver branch: 30 zero-weight, 30 equal-weight,
  60 weights-{0,1} (0-1 BFS), 60 max-weight-16 (Dial),
  60 weights to 10^12 (heap Dijkstra) — self-loops, parallel edges
  and zero cycles included by construction.
- Bidirectional branch: n=4000, m=32000, 6 single-target queries vs
  brute force — PASS.
- No-edges, parallel edges + zero cycle, duplicate queries, s == t,
  and a 29-hop chain of 10^12 edges (answer 2.9×10^13, past 2^53) —
  PASS.
- Kit examples through the CLI: ex1-brief, ex2-edges, ex3-single,
  p1-practice all byte-identical to the kit reference outputs;
  p1-practice 0.13–0.18 s including interpreter start.
- Grading shape verified directly: case placed at `/input/case1.in`,
  `python3 main.py` wrote `/output/case1.out` byte-identical to the
  kit reference in 0.155 s wall.

Perf within the kit reach bound (≤160k nodes+edges over distinct
sources), solver time only:

- One source, max shape n=25000, m=60000, q=50000: 0.21–0.23 s.
- 400 distinct sources in 100-node components, m=60000, q=50000:
  0.18 s.

Hidden-test caps are 1.65 s (1.2 s edge graphs, 0.6 s no edges), so
both shapes sit far inside the cap. `.makefun/owner.json` is 58 bytes.
