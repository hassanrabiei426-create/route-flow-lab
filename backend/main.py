from contextlib import asynccontextmanager
from typing import Dict, List, Tuple
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

try:
    from backend.algorithms import Graph, bfs_shortest_hops, dijkstra
    from backend.database import Base, engine, get_db
    from backend.models import RouteComparisonRun
except ModuleNotFoundError:
    from algorithms import Graph, bfs_shortest_hops, dijkstra
    from database import Base, engine, get_db
    from models import RouteComparisonRun


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Route & Flow Lab API", version="0.2.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RouteRequest(BaseModel):
    graph: Dict[str, List[Tuple[str, float]]]
    start: str
    goal: str


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "Route & Flow Lab"}


@app.post("/compare-routes")
def compare_routes(payload: RouteRequest, db: Session = Depends(get_db)) -> dict:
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
    results = [dijkstra_res, bfs_res]

    run_record = RouteComparisonRun(
        start_node=payload.start,
        goal_node=payload.goal,
        graph_json=payload.graph,
        results_json=results,
    )
    db.add(run_record)
    db.commit()
    db.refresh(run_record)

    return {
        "run_id": run_record.id,
        "start": payload.start,
        "goal": payload.goal,
        "results": results,
    }


@app.get("/history")
def get_history(limit: int = 20, db: Session = Depends(get_db)) -> dict:
    runs = (
        db.query(RouteComparisonRun)
        .order_by(RouteComparisonRun.id.desc())
        .limit(limit)
        .all()
    )
    return {
        "count": len(runs),
        "runs": [
            {
                "id": r.id,
                "start": r.start_node,
                "goal": r.goal_node,
                "results": r.results_json,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in runs
        ],
    }
