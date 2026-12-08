param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("up", "down", "status", "test", "db", "logs")]
    [string]$Action
)

switch ($Action) {
    "up" {
        docker compose up -d --build
        docker compose ps
    }
    "down" {
        docker compose down
    }
    "status" {
        docker compose ps
        Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -ErrorAction SilentlyContinue
    }
    "test" {
        python -m pytest -v
    }
    "db" {
        docker exec -it -e PGPASSWORD=algolab_password route-flow-lab-db psql -U algolab -d routeflow
    }
    "logs" {
        docker compose logs -f --tail=100
    }
}

