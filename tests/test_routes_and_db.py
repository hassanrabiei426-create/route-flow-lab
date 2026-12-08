from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base, get_db
from backend.main import app


def test_algorithms_and_history_lifecycle():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.json()["status"] == "ok"

    payload = {
        "graph": {
            "A": [["B", 4], ["C", 2]],
            "B": [["C", 1], ["D", 5]],
            "C": [["D", 8], ["E", 10]],
            "D": [["E", 2], ["F", 6]],
            "E": [["F", 3]],
            "F": [],
        },
        "start": "A",
        "goal": "F",
    }

    compare_resp = client.post("/compare-routes", json=payload)
    assert compare_resp.status_code == 200
    data = compare_resp.json()
    run_id = data["run_id"]
    algo_map = {item["algorithm"]: item for item in data["results"]}

    assert set(algo_map.keys()) == {"Dijkstra", "BFS", "A*", "Bellman-Ford"}
    assert algo_map["Dijkstra"]["cost"] == 14.0
    assert algo_map["A*"]["cost"] == 14.0
    assert algo_map["Bellman-Ford"]["cost"] == 14.0
    assert algo_map["BFS"]["path"] == ["A", "B", "D", "F"]

    history_resp = client.get("/history")
    assert history_resp.status_code == 200
    assert history_resp.json()["count"] >= 1

    del_resp = client.delete(f"/history/{run_id}")
    assert del_resp.status_code == 200
    assert del_resp.json()["deleted"] is True

    app.dependency_overrides.clear()
