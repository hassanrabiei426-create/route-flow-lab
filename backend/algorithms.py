from collections import deque
import heapq
import time
from typing import Dict, List, Optional, Tuple


Graph = Dict[str, List[Tuple[str, float]]]


def dijkstra(graph: Graph, start: str, goal: str) -> dict:
    start_time = time.perf_counter()
    distances: Dict[str, float] = {node: float("inf") for node in graph}
    distances[start] = 0.0
    previous: Dict[str, Optional[str]] = {node: None for node in graph}
    pq: List[Tuple[float, str]] = [(0.0, start)]
    visited_nodes = 0

    while pq:
        current_cost, current_node = heapq.heappop(pq)
        if current_cost > distances.get(current_node, float("inf")):
            continue

        visited_nodes += 1
        if current_node == goal:
            break

        for neighbor, weight in graph.get(current_node, []):
            new_cost = current_cost + weight
            if new_cost < distances.get(neighbor, float("inf")):
                distances[neighbor] = new_cost
                previous[neighbor] = current_node
                heapq.heappush(pq, (new_cost, neighbor))

    path = _reconstruct_path(previous, start, goal)
    elapsed_ms = (time.perf_counter() - start_time) * 1000
    cost = distances[goal] if path else None

    return {
        "algorithm": "Dijkstra",
        "path": path,
        "cost": cost,
        "visited_nodes": visited_nodes,
        "execution_ms": round(elapsed_ms, 4),
    }


def bfs_shortest_hops(graph: Graph, start: str, goal: str) -> dict:
    start_time = time.perf_counter()
    queue: deque[str] = deque([start])
    previous: Dict[str, Optional[str]] = {start: None}
    visited = {start}
    visited_nodes = 0

    while queue:
        current = queue.popleft()
        visited_nodes += 1
        if current == goal:
            break

        for neighbor, _ in graph.get(current, []):
            if neighbor not in visited:
                visited.add(neighbor)
                previous[neighbor] = current
                queue.append(neighbor)

    path = _reconstruct_path(previous, start, goal)
    elapsed_ms = (time.perf_counter() - start_time) * 1000
    hops = (len(path) - 1) if path else None

    return {
        "algorithm": "BFS (Hops)",
        "path": path,
        "cost": hops,
        "visited_nodes": visited_nodes,
        "execution_ms": round(elapsed_ms, 4),
    }


def _reconstruct_path(previous: Dict[str, Optional[str]], start: str, goal: str) -> List[str]:
    if goal not in previous:
        return []
    path: List[str] = []
    curr: Optional[str] = goal
    while curr is not None:
        path.append(curr)
        if curr == start:
            break
        curr = previous.get(curr)
    path.reverse()
    return path if path and path[0] == start else []


if __name__ == "__main__":
    sample_graph: Graph = {
        "A": [("B", 4), ("C", 2)],
        "B": [("C", 1), ("D", 5)],
        "C": [("D", 8), ("E", 10)],
        "D": [("E", 2), ("F", 6)],
        "E": [("F", 3)],
        "F": [],
    }

    for fn in (dijkstra, bfs_shortest_hops):
        print(fn(sample_graph, "A", "F"))
