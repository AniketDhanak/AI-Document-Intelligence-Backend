from pydantic import BaseModel, Field
from typing import Optional

class DashboardSummary(BaseModel):
    total_spend: float = Field(..., example=10000.0)
    trend_percentage: float = Field(..., example=5.0)
    trend_direction: str = Field(..., example="up")
    
    
class DashboardChart(BaseModel):
    labels: list[str]
    data: list[float]

class DashboardMetrics(BaseModel):
    average_accuracy: float
    documents_today: int
    manual_review_count: int

class DashboardResponse(BaseModel):
    summary: DashboardSummary
    chart: DashboardChart
    metrics: DashboardMetrics            