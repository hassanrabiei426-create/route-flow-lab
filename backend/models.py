from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, JSON, String

try:
    from backend.database import Base
except ModuleNotFoundError:
    from database import Base


class RouteComparisonRun(Base):
    __tablename__ = "route_comparison_runs"

    id = Column(Integer, primary_key=True, index=True)
    start_node = Column(String(64), nullable=False)
    goal_node = Column(String(64), nullable=False)
    graph_json = Column(JSON, nullable=False)
    results_json = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
