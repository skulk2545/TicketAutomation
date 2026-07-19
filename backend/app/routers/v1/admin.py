from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse, Response
from sqlalchemy.orm import Session
import io

from app.core.database import get_db
from app.routers.deps import RoleChecker
from app.services.reporting import ReportingService
from app.domain.models.models import User, Department

router = APIRouter(prefix="/admin", tags=["Admin Actions"])

# Protect all admin actions
admin_guard = Depends(RoleChecker(["Admin"]))

@router.get("/reports/pdf", dependencies=[admin_guard])
def export_pdf_report(db: Session = Depends(get_db)):
    pdf_buffer = ReportingService.generate_pdf_report(db)
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=it_ops_report.pdf"}
    )

@router.get("/reports/csv", dependencies=[admin_guard])
def export_csv_report(db: Session = Depends(get_db)):
    csv_data = ReportingService.generate_csv_report(db)
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=it_ops_report.csv"}
    )

@router.get("/dashboard/stats", dependencies=[admin_guard])
def get_dashboard_stats(db: Session = Depends(get_db)):
    from app.domain.models.models import Ticket, SLAMonitor
    total = db.query(Ticket).count()
    open_tickets = db.query(Ticket).filter(Ticket.status == "Submitted").count()
    pending = db.query(Ticket).filter(Ticket.status == "Pending User").count()
    resolved = db.query(Ticket).filter(Ticket.status == "Resolved").count()
    closed = db.query(Ticket).filter(Ticket.status == "Closed").count()
    
    # Calculate simple mock average resolution time
    avg_resolution = "2.4 Hours"
    
    # Count SLA Breaches
    sla_breaches = db.query(SLAMonitor).filter(SLAMonitor.is_breached == True).count()
    
    # Category Distribution
    from sqlalchemy import func
    categories = db.query(Ticket.category, func.count(Ticket.id)).group_by(Ticket.category).all()
    cat_distribution = {c[0] or "Unassigned": c[1] for c in categories}
    
    return {
        "total_tickets": total,
        "open": open_tickets,
        "pending": pending,
        "resolved": resolved,
        "closed": closed,
        "avg_resolution_time": avg_resolution,
        "sla_breached_count": sla_breaches,
        "category_distribution": cat_distribution
    }
