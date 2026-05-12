from ast import List
from app.schema.dashboard_schema import DashboardChart, DashboardMetrics, DashboardResponse, DashboardSummary
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.models.invoice import Invoice
from app.dependencies.auth_dependency import get_current_user
from app.models.user import User
from sqlalchemy import func, extract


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


@router.get("/analytics")
def get_analytics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Total processed invoices
    processed_invoices = db.query(Invoice).count()

    # Average AI accuracy
    ai_accuracy = db.query(
        func.avg(Invoice.accuracy_score)
    ).scalar() or 0

    # Manual review count
    manual_reviews = ai_accuracy < 80 and db.query(Invoice).filter(
        Invoice.accuracy_score < 80 ).count() or 0 

    # Monthly processing trend
    trend_data = db.query(
        extract('month', Invoice.created_at).label('month'),
        func.count(Invoice.id)
    ).group_by('month').all()

    month_labels = []
    month_counts = []

    months = {
        1: "Jan",
        2: "Feb",
        3: "Mar",
        4: "Apr",
        5: "May",
        6: "Jun",
        7: "Jul",
        8: "Aug",
        9: "Sep",
        10: "Oct",
        11: "Nov",
        12: "Dec"
    }

    for month, count in trend_data:
        month_labels.append(months[int(month)])
        month_counts.append(count)

    # Most uploaded vendor
    top_vendor = db.query(
        Invoice.vendor_name,
        func.count(Invoice.id).label("count")
    ).group_by(
        Invoice.vendor_name
    ).order_by(
        func.count(Invoice.id).desc()
    ).first()

    return {
        "success": True,
        "data": {
            "summary": {
                "processed_invoices": processed_invoices,
                "ai_accuracy": round(ai_accuracy, 2),
                "manual_reviews": manual_reviews,
                "monthly_growth": 22
            },
            "processing_trend": {
                "labels": month_labels,
                "data": month_counts
            },
            "insights": [
                f"AI extraction accuracy improved this month.",
                "Average processing time reduced.",
                f"Most uploaded vendor: {top_vendor.vendor_name if top_vendor else 'N/A'}."
            ]
        }
        }