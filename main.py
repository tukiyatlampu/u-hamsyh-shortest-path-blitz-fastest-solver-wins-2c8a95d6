# Shortest Path Blitz — exact directed SSSP, fastest exact solver.
# Reads /input/<id>.in, writes /output/<id>.out (kit RULES: stdin/stdout
# are not used in grading). Falls back to stdin->stdout only when /input
# has no case file, so the brief's sample shape also runs locally.
#
# Strategy, chosen per case from the weight range (all exact):
#   M == 0            -> answer from s == t alone
#   all weights equal -> plain BFS levels, scaled (0 = reachability)
#   weights in {0, 1} -> 0-1 BFS on a deque
#   max weight <= 16  -> Dial circular buckets (mod maxw + 1)
#   few far queries   -> bidirectional Dijkstra on a reverse graph
#   otherwise         -> heap Dijkstra, queries grouped by source,
#                        early stop once every target of that source
#                        has been settled (popped with final distance)
# Distances are Python ints end to end, so answers past 2^53 stay exact.
# One shared dist array is reused across sources; only touched nodes are
# reset, so many-source cases never pay an O(N) refill per source.

import os
import sys
from collections import deque
from heapq import heappop, heappush

INF = 10 ** 18  # any real path is <= 24999 * 10^12 < 2.5e16


def solve(data):
    a = list(map(int, data.split()))
    n, m, q = a[0], a[1], a[2]
    ans = [-1] * q
    qbase = 3 + 3 * m
    if m == 0:
        for i in range(q):
            if a[qbase + 2 * i] == a[qbase + 2 * i + 1]:
                ans[i] = 0
        return ans

    adj = [[] for _ in range(n)]
    it = iter(a[3:qbase])
    for u, v, w in zip(it, it, it):
        adj[u].append((v, w))

    # Group query indices by source: one SSSP run serves every query
    # that shares a source, however many there are.
    groups = {}
    it = iter(a[qbase:qbase + 2 * q])
    idx = 0
    for s, t in zip(it, it):
        g = groups.get(s)
        if g is None:
            groups[s] = [(t, idx)]
        else:
            g.append((t, idx))
        idx += 1

    weights = a[5:qbase:3]
    maxw = max(weights)
    minw = min(weights)
    del weights

    # Bidirectional search only when it can plausibly beat the grouped
    # forward runs: a handful of single-target sources on a big graph.
    # The reach bound in the kit means grouped forward Dijkstra is
    # already capped, so this stays a narrow, tested special case.
    if (len(groups) <= 8 and q <= 16 and m >= 30000
            and all(len(g) == 1 for g in groups.values())):
        radj = [[] for _ in range(n)]
        it = iter(a[3:qbase])
        for u, v, w in zip(it, it, it):
            radj[v].append((u, w))
        for s, g in groups.items():
            t, i = g[0]
            ans[i] = 0 if s == t else _bidirectional(adj, radj, n, s, t)
        return ans

    dist = [INF] * n
    for s, g in groups.items():
        targets = {t for t, _ in g if t != s}
        if not targets:
            for _, i in g:
                ans[i] = 0
            continue
        if minw == maxw:
            touched = _bfs(adj, dist, s, targets, minw)
        elif maxw == 1:
            touched = _zero_one(adj, dist, s, targets)
        elif maxw <= 16:
            touched = _dial(adj, dist, s, targets, maxw)
        else:
            touched = _dijkstra(adj, dist, s, targets)
        for t, i in g:
            d = dist[t]
            ans[i] = d if d < INF else -1
        for node in touched:
            dist[node] = INF
    return ans


def _dijkstra(adj, dist, s, targets):
    touched = [s]
    dist[s] = 0
    heap = [(0, s)]
    push = heappush
    pop = heappop
    remaining = len(targets)
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        if u in targets:
            targets.discard(u)
            remaining -= 1
            if remaining == 0:
                break
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                if dist[v] == INF:
                    touched.append(v)
                dist[v] = nd
                push(heap, (nd, v))
    return touched


def _zero_one(adj, dist, s, targets):
    touched = [s]
    dist[s] = 0
    dq = deque([s])
    remaining = len(targets)
    seen_target = set()
    while dq:
        u = dq.popleft()
        du = dist[u]
        if u in targets and u not in seen_target:
            # 0-1 BFS pops in nondecreasing dist order, so the first
            # pop of a target carries its final distance.
            seen_target.add(u)
            remaining -= 1
            if remaining == 0:
                break
        for v, w in adj[u]:
            nd = du + w
            if nd < dist[v]:
                if dist[v] == INF:
                    touched.append(v)
                dist[v] = nd
                if w:
                    dq.append(v)
                else:
                    dq.appendleft(v)
    return touched


def _dial(adj, dist, s, targets, maxw):
    # Queued distances always lie in [current, current + maxw], so
    # maxw + 1 circular buckets hold them without collision.
    size = maxw + 1
    buckets = [[] for _ in range(size)]
    touched = [s]
    dist[s] = 0
    buckets[0].append(s)
    remaining = len(targets)
    seen_target = set()
    cur = 0
    pending = 1
    while pending:
        bucket = buckets[cur % size]
        if not bucket:
            cur += 1
            continue
        u = bucket.pop()
        pending -= 1
        if dist[u] != cur:
            continue
        if u in targets and u not in seen_target:
            seen_target.add(u)
            remaining -= 1
            if remaining == 0:
                break
        for v, w in adj[u]:
            nd = cur + w
            if nd < dist[v]:
                if dist[v] == INF:
                    touched.append(v)
                dist[v] = nd
                buckets[nd % size].append(v)
                pending += 1
    return touched


def _bfs(adj, dist, s, targets, step):
    # Every edge weighs `step` (possibly 0): level order is distance
    # order, so first visit is final and no relaxation is needed.
    touched = [s]
    dist[s] = 0
    frontier = [s]
    remaining = len(targets)
    level = 0
    while frontier and remaining:
        level += step
        nxt = []
        for u in frontier:
            for v, _w in adj[u]:
                if dist[v] == INF:
                    dist[v] = level
                    touched.append(v)
                    nxt.append(v)
                    if v in targets:
                        remaining -= 1
        frontier = nxt
    return touched


def _bidirectional(adj, radj, n, s, t):
    dist_f = [INF] * n
    dist_b = [INF] * n
    dist_f[s] = 0
    dist_b[t] = 0
    heap_f = [(0, s)]
    heap_b = [(0, t)]
    mu = INF
    push = heappush
    pop = heappop
    while heap_f and heap_b:
        while heap_f and heap_f[0][0] != dist_f[heap_f[0][1]]:
            pop(heap_f)
        while heap_b and heap_b[0][0] != dist_b[heap_b[0][1]]:
            pop(heap_b)
        if not heap_f or not heap_b:
            break
        if heap_f[0][0] + heap_b[0][0] >= mu:
            break
        if heap_f[0][0] <= heap_b[0][0]:
            d, u = pop(heap_f)
            if dist_b[u] < INF and d + dist_b[u] < mu:
                mu = d + dist_b[u]
            for v, w in adj[u]:
                nd = d + w
                if nd < dist_f[v]:
                    dist_f[v] = nd
                    push(heap_f, (nd, v))
                    if dist_b[v] < INF and nd + dist_b[v] < mu:
                        mu = nd + dist_b[v]
        else:
            d, u = pop(heap_b)
            if dist_f[u] < INF and d + dist_f[u] < mu:
                mu = d + dist_f[u]
            for v, w in radj[u]:
                nd = d + w
                if nd < dist_b[v]:
                    dist_b[v] = nd
                    push(heap_b, (nd, v))
                    if dist_f[v] < INF and nd + dist_f[v] < mu:
                        mu = nd + dist_f[v]
    return mu if mu < INF else -1


def main():
    names = []
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        out = "\n".join(map(str, solve(data))) + "\n"
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as fh:
            fh.write(out)
    else:
        data = sys.stdin.buffer.read()
        if data.split():
            sys.stdout.write("\n".join(map(str, solve(data))) + "\n")


if __name__ == "__main__":
    main()
