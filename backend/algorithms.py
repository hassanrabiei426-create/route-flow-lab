from collections import deque
import heapq
import math
import time
from typing import Callable, Dict, List, Optional, Tuple

Graph = Dict[str, List[Tuple[str, float]]]


def _reconstruct_path(parent: Dict[str, Optional[str]], start: str, goal: str) -> List[str]:
    if goal not in parent and start != goal:
        return []
    path: List[str] = []
    curr: Optional[str] = goal
    while curr is not None:
        path.append(curr)
        if curr == start:
            break
        curr = parent.get(curr)
    path.reverse()
    return path if path and path[0] == start else []


def dijkstra(graph: Graph, start: str, goal: str) -> dict:
    t0 = time.perf_counter()
    dist: Dict[str, float] = {node: math.inf for node in graph}
    parent: Dict[str, Optional[str]] = {node: None for node in graph}
    visited = set()

    dist[start] = 0.0
    pq: List[Tuple[float, str]] = [(0.0, start)]

    while pq:
        d, u = heapq.heappop(pq)
        if u in visited:
            continue
        visited.add(u)
        if u == goal:
            break
        for v, w in graph.get(u, []):
            nd = d + float(w)
            if nd < dist.get(v, math.inf):
                dist[v] = nd
                parent[v] = u
                heapq.heappush(pq, (nd, v))

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 4)
    path = _reconstruct_path(parent, start, goal)
    cost = None if not path or math.isinf(dist.get(goal, math.inf)) else round(dist[goal], 4)

    return {
        "algorithm": "Dijkstra",
        "path": path,
        "cost": cost,
        "visited_nodes": len(visited),
        "execution_ms": elapsed_ms,
    }


def bfs_shortest_hops(graph: Graph, start: str, goal: str) -> dict:
    t0 = time.perf_counter()
    visited = {start}
    parent: Dict[str, Optional[str]] = {start: None}
    hops: Dict[str, int] = {start: 0}
    queue = deque([start])

    while queue:
        u = queue.popleft()
        if u == goal:
            break
        for v, _ in graph.get(u, []):
            if v not in visited:
                visited.add(v)
                parent[v] = u
                hops[v] = hops[u] + 1
                queue.append(v)

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 4)
    path = _reconstruct_path(parent, start, goal)
    cost = hops.get(goal) if path else None

    return {
        "algorithm": "BFS",
        "path": path,
        "cost": cost,
        "visited_nodes": len(visited),
        "execution_ms": elapsed_ms,
    }


def astar(
    graph: Graph,
    start: str,
    goal: str,
    heuristic: Optional[Callable[[str, str], float]] = None,
) -> dict:
    t0 = time.perf_counter()
    h_fn = heuristic or (lambda _u, _g: 0.0)

    g_score: Dict[str, float] = {node: math.inf for node in graph}
    parent: Dict[str, Optional[str]] = {node: None for node in graph}
    closed = set()

    g_score[start] = 0.0
    pq: List[Tuple[float, float, str]] = [(float(h_fn(start, goal)), 0.0, start)]

    while pq:
        _, g_curr, u = heapq.heappop(pq)
        if u in closed:
            continue
        closed.add(u)
        if u == goal:
            break
        for v, w in graph.get(u, []):
            tentative_g = g_curr + float(w)
            if tentative_g < g_score.get(v, math.inf):
                g_score[v] = tentative_g
                parent[v] = u
                f_score = tentative_g + float(h_fn(v, goal))
                heapq.heappush(pq, (f_score, tentative_g, v))

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 4)
    path = _reconstruct_path(parent, start, goal)
    cost = None if not path or math.isinf(g_score.get(goal, math.inf)) else round(g_score[goal], 4)

    return {
        "algorithm": "A*",
        "path": path,
        "cost": cost,
        "visited_nodes": len(closed),
        "execution_ms": elapsed_ms,
    }


def bellman_ford(graph: Graph, start: str, goal: str) -> dict:
    t0 = time.perf_counter()
    nodes = list(graph.keys())
    if start not in graph:
        nodes.append(start)

    dist: Dict[str, float] = {n: math.inf for n in nodes}
    parent: Dict[str, Optional[str]] = {n: None for n in nodes}
    dist[start] = 0.0

    relaxations = 0
    for _ in range(max(len(nodes) - 1, 0)):
        updated = False
        for u in nodes:
            if math.isinf(dist[u]):
                continue
            for v, w in graph.get(u, []):
                if v not in dist:
                    dist[v] = math.inf
                    parent[v] = None
                nd = dist[u] + float(w)
                if nd < dist[v]:
                    dist[v] = nd
                    parent[v] = u
                    updated = True
                    relaxations += 1
        if not updated:
            break

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 4)
    path = _reconstruct_path(parent, start, goal)
    cost = None if not path or math.isinf(dist.get(goal, math.inf)) else round(dist[goal], 4)

    return {
        "algorithm": "Bellman-Ford",
        "path": path,
        "cost": cost,
        "visited_nodes": relaxations,
        "execution_ms": elapsed_ms,
    }
