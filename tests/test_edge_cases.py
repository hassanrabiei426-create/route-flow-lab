from fastapi.testclient import TestClient

from backend.algorithms import bellman_ford
from backend.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "ok"


def test_bellman_ford_same_start_and_goal():
    graph = {"A": [("B", 2.0)], "B": []}
    result = bellman_ford(graph, "A", "A")
    assert result["path"] == ["A"]
    assert result["cost"] == 0.0


def test_bellman_ford_unreachable_goal():
    graph = {"A": [("B", 3.0)], "B": [], "C": []}
    result = bellman_ford(graph, "A", "C")
    assert result["path"] == []
    assert result["cost"] is None


def test_bellman_ford_missing_start_node():
    graph = {"A": [("B", 1.0)], "B": []}
    result = bellman_ford(graph, "X", "B")
    assert result["path"] == []
    assert result["cost"] is None
