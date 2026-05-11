from ast import List
from app.schema.dashboard_schema import DashboardChart, DashboardMetrics, DashboardResponse, DashboardSummary
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.models.invoice import Invoice
from app.dependencies.auth_dependency import get_current_user
from app.models.user import User
from sqlalchemy import func


router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get(
    "/dashboard-web",
    response_model=DashboardResponse
)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # ----------------------------
    # TOTAL SPEND
    # ----------------------------

    total_spend = db.query(
        func.sum(Invoice.total_amount)
    ).filter(
        Invoice.user_id == current_user.id
    ).scalar() or 0

    # ----------------------------
    # CURRENT MONTH
    # ----------------------------

    current_month_total = db.query(
        func.sum(Invoice.total_amount)
    ).filter(
        Invoice.user_id == current_user.id
    ).scalar() or 0

    # Dummy previous month logic for now
    previous_month_total = 3000

    trend_percentage = 0

    if previous_month_total > 0:
        trend_percentage = round(
            (
                (current_month_total - previous_month_total)
                / previous_month_total
            ) * 100,
            2
        )

    trend_direction = (
        "up"
        if trend_percentage >= 0
        else "down"
    )

    # ----------------------------
    # CHART DATA
    # ----------------------------

    monthly_data = (
    db.query(
        func.month(Invoice.date).label("month_number"),
        func.monthname(Invoice.date).label("month_name"),
        func.sum(Invoice.total_amount).label("total")
    )
    .filter(
        Invoice.user_id == current_user.id,
        Invoice.date.isnot(None)   # ✅ IMPORTANT
    )
    .group_by(
        func.month(Invoice.date),
        func.monthname(Invoice.date)
    )
    .order_by(func.month(Invoice.date))
    .all()
)

    labels = [
    item.month_name[:3]
    if item.month_name
    else "N/A"
    for item in monthly_data
]
    data = [float(item[2]) for item in monthly_data]

    # ----------------------------
    # METRICS
    # ----------------------------

    average_accuracy = db.query(
        func.avg(Invoice.accuracy_score)
    ).filter(
        Invoice.user_id == current_user.id
    ).scalar() or 0

    documents_today = db.query(Invoice).filter(
        Invoice.user_id == current_user.id
    ).count()

    manual_review_count = db.query(Invoice).filter(
        Invoice.user_id == current_user.id,
        Invoice.accuracy_score < 80
    ).count()

    return DashboardResponse(
        summary=DashboardSummary(
            total_spend=round(total_spend, 2),
            trend_percentage=trend_percentage,
            trend_direction=trend_direction
        ),

        chart=DashboardChart(
            labels=labels,
            data=data
        ),

        metrics=DashboardMetrics(
            average_accuracy=round(average_accuracy, 2),
            documents_today=documents_today,
            manual_review_count=manual_review_count
        )
    )