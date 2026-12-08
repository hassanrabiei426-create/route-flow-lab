from typing import Dict, List, Tuple
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

try:
    from backend.algorithms import Graph, bfs_shortest_hops, dijkstra
except ModuleNotFoundError:
    from algorithms import Graph, bfs_shortest_hops, dijkstra

app = FastAPI(title="Route & Flow Lab API", version="0.1.0")


class RouteRequest(BaseModel):
    graph: Dict[str, List[Tuple[str, float]]]
    start: str
    goal: str


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "Route & Flow Lab"}


@app.post("/compare-routes")
def compare_routes(payload: RouteRequest) -> dict:
    if payload.start not in payload.graph:
        raise HTTPException(status_code=400, detail="Start node not found in graph")
    if payload.goal not in payload.graph:
        raise HTTPException(status_code=400, detail="Goal node not found in graph")

    typed_graph: Graph = {
        node: [(nbr, float(weight)) for nbr, weight in edges]
        for node, edges in payload.graph.items()
    }

    dijkstra_res = dijkstra(typed_graph, payload.start, payload.goal)
    bfs_res = bfs_shortest_hops(typed_graph, payload.start, payload.goal)

    return {
        "start": payload.start,
        "goal": payload.goal,
        "results": [dijkstra_res, bfs_res],
    }
