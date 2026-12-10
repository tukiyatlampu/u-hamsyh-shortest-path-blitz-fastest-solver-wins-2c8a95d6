"""Zero-fail QA: kit examples, random graphs vs Bellman-Ford brute
force across every solver branch, and a large-graph timing run."""
import random
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from main import solve  # noqa: E402


def brute(n, edges, queries):
    out = []
    for s, t in queries:
        dist = [10 ** 30] * n
        dist[s] = 0
        for _ in range(n):
            changed = False
            for u, v, w in edges:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            if not changed:
                break
        out.append(dist[t] if dist[t] < 10 ** 29 else -1)
    return out


def encode(n, edges, queries):
    lines = [f"{n} {len(edges)} {len(queries)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    lines += [f"{s} {t}" for s, t in queries]
    return ("\n".join(lines) + "\n").encode()


def random_case(rng, n, m, q, wmax, wmin=0):
    edges = [(rng.randrange(n), rng.randrange(n),
              rng.randint(wmin, wmax)) for _ in range(m)]
    queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
    return edges, queries


def check(label, n, edges, queries):
    got = solve(encode(n, edges, queries))
    want = brute(n, edges, queries)
    assert got == want, f"{label}: got {got} want {want}"
    print(f"PASS {label} (n={n} m={len(edges)} q={len(queries)})")


def main():
    rng = random.Random(20261210)
    # Every branch: equal weights (incl. 0), 0-1, Dial, heap Dijkstra.
    for trial in range(30):
        n = rng.randint(1, 40)
        e, qq = random_case(rng, n, rng.randint(0, 160), rng.randint(1, 30), 0)
        check(f"zero-weight #{trial}", n, e, qq)
    for trial in range(30):
        n = rng.randint(1, 40)
        e, qq = random_case(rng, n, rng.randint(0, 160), rng.randint(1, 30), 7, 7)
        check(f"equal-weight #{trial}", n, e, qq)
    for trial in range(60):
        n = rng.randint(1, 50)
        e, qq = random_case(rng, n, rng.randint(0, 250), rng.randint(1, 40), 1)
        check(f"0-1 BFS #{trial}", n, e, qq)
    for trial in range(60):
        n = rng.randint(1, 50)
        e, qq = random_case(rng, n, rng.randint(0, 250), rng.randint(1, 40), 16)
        check(f"Dial #{trial}", n, e, qq)
    for trial in range(60):
        n = rng.randint(1, 50)
        e, qq = random_case(rng, n, rng.randint(0, 250), rng.randint(1, 40),
                            10 ** 12)
        check(f"Dijkstra #{trial}", n, e, qq)
    # Bidirectional branch: big graph, few single-target sources.
    n, m = 4000, 32000
    e, _ = random_case(rng, n, m, 1, 10 ** 9)
    qq = [(rng.randrange(n), rng.randrange(n)) for _ in range(6)]
    check("bidirectional", n, e, qq)
    # No edges, self queries, duplicates, parallel edges, zero cycles.
    check("no-edges", 3, [], [(0, 0), (0, 1), (2, 2)])
    check("parallel+zero-cycle", 4,
          [(0, 1, 9), (0, 1, 2), (1, 2, 0), (2, 1, 0), (2, 3, 5)],
          [(0, 3), (0, 3), (3, 0), (1, 1)])
    # Exactness past 2^53.
    big = 10 ** 12
    check("past-2^53", 30,
          [(i, i + 1, big) for i in range(29)], [(0, 29)])
    # Kit examples through the real CLI shape (stdin fallback).
    kit = HERE.parents[1] / "kits" / HERE.name / (HERE.name + "-kit")
    for name in ("ex1-brief", "ex2-edges", "ex3-single", "p1-practice"):
        data = (kit / "examples" / "input" / f"{name}.in").read_bytes()
        want = (kit / "examples" / "reference" / f"{name}.out").read_text()
        t0 = time.perf_counter()
        proc = subprocess.run([sys.executable, str(HERE / "main.py")],
                              input=data, capture_output=True)
        dt = time.perf_counter() - t0
        assert proc.returncode == 0, proc.stderr.decode()
        assert proc.stdout.decode() == want, name
        print(f"PASS kit example {name} in {dt:.3f}s")
    # Perf within the kit reach bound (<=160k nodes+edges summed over
    # distinct sources): one source, max graph, max queries.
    n, m, q = 25000, 60000, 50000
    e = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 10 ** 12))
         for _ in range(m)]
    qq = [(0, rng.randrange(n)) for _ in range(q)]
    data = encode(n, e, qq)
    t0 = time.perf_counter()
    got = solve(data)
    dt = time.perf_counter() - t0
    assert len(got) == q
    print(f"PERF one-source max-shape n={n} m={m} q={q}: {dt:.3f}s")
    # Perf: 400 distinct sources in 100-node components (reach ~136k).
    e = []
    for comp in range(250):
        base = comp * 100
        for _ in range(240):
            e.append((base + rng.randrange(100), base + rng.randrange(100),
                      rng.randint(0, 10 ** 12)))
    sources = [rng.randrange(250) * 100 + rng.randrange(100)
               for _ in range(400)]
    qq = []
    for i in range(q):
        s = sources[i % 400]
        qq.append((s, (s // 100) * 100 + rng.randrange(100)))
    data = encode(n, e, qq)
    t0 = time.perf_counter()
    got = solve(data)
    dt = time.perf_counter() - t0
    assert len(got) == q
    print(f"PERF 400-source components m={len(e)} q={q}: {dt:.3f}s")
    print("ALL PASS")


if __name__ == "__main__":
    main()
