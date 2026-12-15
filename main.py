"""Minimum Spanning Tree Blitz: exact MST total weight solver.

Reads the single graph file in /input, writes the total weight of a
minimum spanning tree (or -1 when the graph is disconnected) to the
matching file in /output.

Kruskal's algorithm, tuned for CPython speed:

* Each edge is packed into one int, ``(w << 32) | (u << 16) | v``
  (the brief bounds vertices to 50,000 < 2**16), so ordering the
  edges is a plain int sort and the endpoints/weight decode with
  shifts. The packing is built with map/operator C loops.
* When every weight is small, a counting-sort bucket pass replaces
  the comparison sort.
* When the graph is very dense (m >> n) the tree completes after
  scanning a small prefix of the sorted edges, so a heap
  (heapify + pop) beats a full sort.
* Union-find uses one list (a root stores its negative component
  size) with path halving, all inlined in the scan loop.
"""

import os
from itertools import repeat
from operator import add, lshift, or_


def _scan_sorted(edges, n):
    par = [-1] * n
    total = 0
    need = n - 1
    taken = 0
    for e in edges:
        v = e & 65535
        u = (e >> 16) & 65535
        if u == v:
            continue
        ru = u
        while par[ru] >= 0:
            p = par[ru]
            gp = par[p]
            if gp >= 0:
                par[ru] = gp
            ru = p
        rv = v
        while par[rv] >= 0:
            p = par[rv]
            gp = par[p]
            if gp >= 0:
                par[rv] = gp
            rv = p
        if ru != rv:
            if par[ru] > par[rv]:
                ru, rv = rv, ru
            par[ru] += par[rv]
            par[rv] = ru
            total += e >> 32
            taken += 1
            if taken == need:
                return total
    return -1


def _scan_heap(edges, n):
    from heapq import heapify, heappop

    heapify(edges)
    par = [-1] * n
    total = 0
    need = n - 1
    taken = 0
    while edges:
        e = heappop(edges)
        v = e & 65535
        u = (e >> 16) & 65535
        if u == v:
            continue
        ru = u
        while par[ru] >= 0:
            p = par[ru]
            gp = par[p]
            if gp >= 0:
                par[ru] = gp
            ru = p
        rv = v
        while par[rv] >= 0:
            p = par[rv]
            gp = par[p]
            if gp >= 0:
                par[rv] = gp
            rv = p
        if ru != rv:
            if par[ru] > par[rv]:
                ru, rv = rv, ru
            par[ru] += par[rv]
            par[rv] = ru
            total += e >> 32
            taken += 1
            if taken == need:
                return total
    return -1


def solve(data):
    nl = data.find(b"\n")
    head = data[: nl if nl >= 0 else len(data)].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1

    toks = data.split()
    us = list(map(int, toks[2::3]))
    vs = list(map(int, toks[3::3]))
    ws = list(map(int, toks[4::3]))
    uv = map(add, map(lshift, us, repeat(16)), vs)
    edges = list(map(or_, map(lshift, ws, repeat(32)), uv))

    mx = max(ws)
    if mx <= 8192:
        buckets = [[] for _ in range(mx + 1)]
        for e in edges:
            buckets[e >> 32].append(e)
        ordered = [e for bucket in buckets for e in bucket]
        return _scan_sorted(ordered, n)
    if m > 20 * n:
        return _scan_heap(edges, n)
    edges.sort()
    return _scan_sorted(edges, n)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    answer = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
