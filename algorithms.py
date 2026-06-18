import heapq
import time
import tracemalloc
import math

INF = float('inf')

# ─────────────────────────────────────────────
#  DIJKSTRA  —  O((V + E) log V)
# ─────────────────────────────────────────────
def dijkstra(graph, src, n):
    dist = [INF] * n
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                heapq.heappush(pq, (dist[v], v))
    return dist


# ─────────────────────────────────────────────
#  BELLMAN-FORD  —  O(V * E)
# ─────────────────────────────────────────────
def bellman_ford(edges, src, n):
    dist = [INF] * n
    dist[src] = 0
    for _ in range(n - 1):
        for u, v, w in edges:
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
            if dist[v] != INF and dist[v] + w < dist[u]:   # undirected
                dist[u] = dist[v] + w
    return dist


# ─────────────────────────────────────────────
#  FLOYD-WARSHALL  —  O(V³)
# ─────────────────────────────────────────────
def floyd_warshall(matrix, n):
    dist = [row[:] for row in matrix]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
    return dist


# ─────────────────────────────────────────────
#  BENCHMARK HELPER
# ─────────────────────────────────────────────
def benchmark(fn, *args):
    tracemalloc.start()
    t0 = time.perf_counter()
    result = fn(*args)
    elapsed = (time.perf_counter() - t0) * 1000   # ms
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, round(elapsed, 4), round(peak / 1024, 2)   # ms, KB


# ─────────────────────────────────────────────
#  GRAPH BUILDERS
# ─────────────────────────────────────────────
def build_random_graph(n, density=0.4, max_weight=20):
    """Returns adjacency list, edge list, and adjacency matrix."""
    import random
    random.seed(42)
    adj   = [[] for _ in range(n)]
    edges = []
    matrix = [[INF] * n for _ in range(n)]
    for i in range(n):
        matrix[i][i] = 0

    for i in range(n):
        for j in range(i + 1, n):
            if random.random() < density:
                w = random.randint(1, max_weight)
                adj[i].append((j, w))
                adj[j].append((i, w))
                edges.append((i, j, w))
                matrix[i][j] = w
                matrix[j][i] = w
    return adj, edges, matrix


def run_analysis(n, src=0):
    adj, edges, matrix = build_random_graph(n)

    d_res, d_time, d_mem = benchmark(dijkstra, adj, src, n)
    b_res, b_time, b_mem = benchmark(bellman_ford, edges, src, n)
    f_res, f_time, f_mem = benchmark(floyd_warshall, matrix, n)

    # Extract single-source distances from Floyd-Warshall
    fw_src_dist = f_res[src]

    return {
        "n": n,
        "dijkstra":     {"time": d_time, "memory": d_mem, "dist": d_res},
        "bellman_ford": {"time": b_time, "memory": b_mem, "dist": b_res},
        "floyd_warshall": {"time": f_time, "memory": f_mem, "dist": fw_src_dist},
    }
