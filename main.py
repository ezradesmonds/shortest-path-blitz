"""Shortest Path Blitz solver: single-source shortest paths, fast.

Reads the single case file from /input/<id>.in, writes one answer per query
to /output/<id>.out. Input: N M Q, then M lines "u v w" (directed edge,
0 <= w <= 10^12), then Q lines "s t". Answer per query: exact minimum
total weight from s to t, or -1 when unreachable; s == t is 0.

Strategy (chosen by measurement, see REPORT.md in the entry dir):
- Parse the whole file at once with map(int, data.split()).
- Group queries by distinct source: one Dijkstra run per source, answering
  every query from that source, stopping as soon as all of that source's
  targets are settled.
- Few distinct sources: fresh [INF]*n distance list per source, binary
  heap (heapq). Many distinct sources (sources * n > 1e6): timestamped
  distance/seen arrays shared across sources, so the per-source fixed
  cost is O(targets + reach) instead of O(n).
- Small max edge weight (<= 64): Dial's algorithm with circular buckets
  (O(1) amortised queue ops, no tuple allocation per relaxation), with a
  scan-budget guard that falls back to the heap if distances grow huge.
- M == 0: trivial answers, no graph built.
- Exact Python integers throughout: answers can exceed 2**53.
"""
import os
import sys
from collections import deque
from heapq import heappop, heappush, heapify

INF = 10 ** 18
DIAL_MAX_W = 64
SCAN_BUDGET = 100_000


def main(input_dir="/input", output_dir="/output"):
    name = os.listdir(input_dir)[0]
    with open(input_dir + "/" + name, "rb") as f:
        data = f.read()
    it = iter(map(int, data.split()))
    n = next(it)
    m = next(it)
    q = next(it)
    if m == 0:
        ans = []
        for _ in range(q):
            s = next(it)
            t = next(it)
            ans.append("0" if s == t else "-1")
        case_id = name[:-3] if name.endswith(".in") else name
        with open(output_dir + "/" + case_id + ".out", "wb") as f:
            f.write(("\n".join(ans) + "\n").encode())
        return
    adj = [[] for _ in range(n)]
    max_w = 0
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        if w > max_w:
            max_w = w
        adj[u].append((v, w))
    by_src = {}
    for qi in range(q):
        s = next(it)
        t = next(it)
        lst = by_src.get(s)
        if lst is None:
            by_src[s] = [(qi, t)]
        else:
            lst.append((qi, t))
    ans = [""] * q
    heappop_l = heappop
    heappush_l = heappush
    use_dial = max_w <= DIAL_MAX_W

    if len(by_src) * n > 1_000_000:
        # ---- timestamp path: many distinct sources (heapq) ----
        dist = [0] * n
        seen = [0] * n
        is_tgt = [0] * n
        stamp = 0
        for s, qlist in by_src.items():
            stamp += 1
            n_tgt = 0
            for _, t in qlist:
                if t != s and is_tgt[t] != stamp:
                    is_tgt[t] = stamp
                    n_tgt += 1
            if n_tgt == 0:
                for qi, _ in qlist:
                    ans[qi] = "0"
                continue
            dist[s] = 0
            seen[s] = stamp
            heap = [(0, s)]
            remaining = n_tgt
            while heap:
                d, u = heappop_l(heap)
                if d != dist[u]:
                    continue
                if is_tgt[u] == stamp:
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if seen[v] != stamp or nd < dist[v]:
                        seen[v] = stamp
                        dist[v] = nd
                        heappush_l(heap, (nd, v))
            for qi, t in qlist:
                if t == s:
                    ans[qi] = "0"
                elif seen[t] == stamp:
                    ans[qi] = str(dist[t])
                else:
                    ans[qi] = "-1"
    else:
        # ---- fresh-list path: few sources ----
        for s, qlist in by_src.items():
            is_tgt = bytearray(n)
            n_tgt = 0
            for _, t in qlist:
                if t != s and not is_tgt[t]:
                    is_tgt[t] = 1
                    n_tgt += 1
            if n_tgt == 0:
                for qi, _ in qlist:
                    ans[qi] = "0"
                continue
            dist = [INF] * n
            dist[s] = 0
            remaining = n_tgt
            if use_dial:
                # ---- Dial's algorithm, circular buckets, scan guard ----
                nb = max_w + 1
                buckets = [deque() for _ in range(nb)]
                buckets[0].append(s)
                settled = bytearray(n)
                pending = 1
                cur = 0
                scanned = 0
                aborted = False
                while pending and remaining:
                    b = buckets[cur % nb]
                    while b:
                        u = b.popleft()
                        pending -= 1
                        if dist[u] != cur:
                            continue
                        settled[u] = 1
                        if is_tgt[u]:
                            remaining -= 1
                            if remaining == 0:
                                break
                        for v, w in adj[u]:
                            nd = cur + w
                            if nd < dist[v]:
                                dist[v] = nd
                                buckets[nd % nb].append(v)
                                pending += 1
                    cur += 1
                    scanned += 1
                    if scanned > SCAN_BUDGET:
                        aborted = True
                        break
                if aborted:
                    # finish with a heap over unsettled nodes with known dist
                    heap = [(dist[v], v) for v in range(n)
                            if dist[v] != INF and not settled[v]]
                    heapify(heap)
                    while heap and remaining:
                        d, u = heappop_l(heap)
                        if d != dist[u]:
                            continue
                        if is_tgt[u]:
                            remaining -= 1
                            if remaining == 0:
                                break
                        for v, w in adj[u]:
                            nd = d + w
                            if nd < dist[v]:
                                dist[v] = nd
                                heappush_l(heap, (nd, v))
            else:
                heap = [(0, s)]
                while heap:
                    d, u = heappop_l(heap)
                    if d != dist[u]:
                        continue
                    if is_tgt[u]:
                        remaining -= 1
                        if remaining == 0:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            heappush_l(heap, (nd, v))
            for qi, t in qlist:
                if t == s:
                    ans[qi] = "0"
                else:
                    dv = dist[t]
                    ans[qi] = str(dv) if dv != INF else "-1"
    case_id = name[:-3] if name.endswith(".in") else name
    with open(output_dir + "/" + case_id + ".out", "wb") as f:
        f.write(("\n".join(ans) + "\n").encode())


def self_check():
    """Built-in correctness check: hand-computed cases + Floyd-Warshall
    comparison on random small graphs. Run: python3 main.py --check
    (never used by the grader, which runs main.py with no arguments)."""
    import random
    import tempfile

    failures = 0

    def run_case(name, text, expected):
        nonlocal failures
        with tempfile.TemporaryDirectory() as td:
            idir, odir = td + "/in", td + "/out"
            os.makedirs(idir)
            os.makedirs(odir)
            with open(idir + "/" + name + ".in", "w") as f:
                f.write(text)
            main(idir, odir)
            with open(odir + "/" + name + ".out") as f:
                got = f.read()
        if got != expected:
            failures += 1
            print(f"FAIL {name}: got {got!r} want {expected!r}")
        else:
            print(f"ok {name}")

    # hand-computed: brief example, s==t, unreachable, zero cycle,
    # parallel edges, answer past 2**53 (10000 x 10**12 = 10**16)
    run_case("brief",
             "4 4 2\n0 1 5\n1 2 3\n0 2 20\n2 3 7\n0 3\n3 0\n",
             "15\n-1\n")
    run_case("selfloop",
             "1 1 2\n0 0 7\n0 0\n0 0\n", "0\n0\n")
    run_case("zerocycle",
             "3 3 1\n0 1 0\n1 2 0\n2 0 0\n0 2\n", "0\n")
    run_case("parallel",
             "2 3 1\n0 1 9\n0 1 3\n0 1 7\n0 1\n", "3\n")
    run_case("big",
             "10001 10000 1\n" +
             "".join(f"{i} {i+1} 1000000000000\n" for i in range(10000)) +
             "0 10000\n", "10000000000000000\n")
    # random small graphs vs Floyd-Warshall
    rng = random.Random(12345)
    for trial in range(200):
        n = rng.randrange(2, 13)
        m = rng.randrange(0, n * 3 + 1)
        edges = []
        for _ in range(m):
            edges.append((rng.randrange(n), rng.randrange(n),
                          rng.choice([0, 1, 2, 7, 10 ** 9, 10 ** 12])))
        q = rng.randrange(1, 21)
        queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
        d = [[INF] * n for _ in range(n)]
        for i in range(n):
            d[i][i] = 0
        for u, v, w in edges:
            if w < d[u][v]:
                d[u][v] = w
        for k in range(n):
            for i in range(n):
                dik = d[i][k]
                if dik == INF:
                    continue
                for j in range(n):
                    nd = dik + d[k][j]
                    if nd < d[i][j]:
                        d[i][j] = nd
        text = (f"{n} {len(edges)} {len(queries)}\n" +
                "".join(f"{u} {v} {w}\n" for u, v, w in edges) +
                "".join(f"{s} {t}\n" for s, t in queries))
        expected = "".join(
            (str(d[s][t]) if d[s][t] != INF else "-1") + "\n" for s, t in queries)
        run_case(f"rand{trial}", text, expected)
    print(f"self-check: {'PASS' if failures == 0 else f'{failures} FAILURES'}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--check":
        raise SystemExit(self_check())
    main()
