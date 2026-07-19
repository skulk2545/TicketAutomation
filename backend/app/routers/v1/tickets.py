from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import datetime

from app.core.database import get_db
from app.domain.models.models import Ticket, User, Comment, AuditHistory
from app.schemas.schemas import TicketCreate, TicketOut, CommentCreate, CommentOut
from app.routers.deps import get_current_user, RoleChecker
from app.services.ai_service import AIService
from app.services.rules_engine import RulesEngine
from app.services.search_service import SearchService

router = APIRouter(prefix="/tickets", tags=["Tickets"])

async def run_ai_processing_task(ticket_id: int, db_session_factory):
    """
    Executes AI prediction classification asynchronously, then processes routing and SLA configurations.
    """
    db: Session = db_session_factory()
    try:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            return
        
        # 1. AI Analysis
        ai_res = await AIService.analyze_ticket(ticket.title, ticket.description)
        ticket.category = ai_res.get("category", "Software")
        ticket.priority = ai_res.get("priority", "Low")
        ticket.sentiment = ai_res.get("sentiment", "Neutral")
        ticket.ai_confidence = ai_res.get("confidence", 0.5)
        ticket.root_cause = ai_res.get("root_cause")
        ticket.suggested_resolution = ai_res.get("suggested_resolution")
        
        # Log Audit event
        audit = AuditHistory(
            ticket_id=ticket.id,
            action="AI_ANALYSIS_COMPLETED",
            new_value=f"Cat: {ticket.category}, Priority: {ticket.priority}, Conf: {ticket.ai_confidence}"
        )
        db.add(audit)
        
        # 2. Rule-based routing
        RulesEngine.evaluate_routing_rules(ticket, db)
        
        # 3. SLA setting
        RulesEngine.calculate_sla(ticket, db)
        
        ticket.status = "In Progress"
        db.commit()
    except Exception as e:
        db.rollback()
        # Log or save error state
    finally:
        db.close()

@router.post("", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    ticket_in: TicketCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ticket = Ticket(
        title=ticket_in.title,
        description=ticket_in.description,
        screenshot_url=ticket_in.screenshot_url,
        creator_id=current_user.id,
        status="Submitted",
        priority="Low"
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    
    # Audit log creation
    audit = AuditHistory(
        ticket_id=ticket.id,
        actor_id=current_user.id,
        action="TICKET_CREATED",
        new_value="Ticket submitted by user"
    )
    db.add(audit)
    db.commit()
    
    # Trigger AI parsing asynchronously in background
    from app.core.database import SessionLocal
    background_tasks.add_task(run_ai_processing_task, ticket.id, SessionLocal)
    
    return ticket

@router.get("", response_model=List[TicketOut])
def list_tickets(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Ticket)
    if current_user.role == "Employee":
        query = query.filter(Ticket.creator_id == current_user.id)
        
    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)
        
    return query.order_by(Ticket.created_at.desc()).all()

@router.get("/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    if current_user.role == "Employee" and ticket.creator_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this ticket")
        
    return ticket

@router.post("/{ticket_id}/comments", response_model=CommentOut)
def add_comment(
    ticket_id: int,
    comment_in: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    if current_user.role == "Employee" and comment_in.is_internal:
         raise HTTPException(status_code=403, detail="Employees cannot submit internal notes")
         
    comment = Comment(
        ticket_id=ticket.id,
        author_id=current_user.id,
        body=comment_in.body,
        is_internal=comment_in.is_internal
    )
    db.add(comment)
    
    # Audit log creation
    audit = AuditHistory(
        ticket_id=ticket.id,
        actor_id=current_user.id,
        action="COMMENT_ADDED",
        new_value=f"Comment type: {'Internal' if comment.is_internal else 'Public'}"
    )
    db.add(audit)
    db.commit()
    db.refresh(comment)
    return comment

@router.post("/{ticket_id}/resolve")
def resolve_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Ensure engineer or admin roles can resolve
    if current_user.role not in ["Support Engineer", "Admin"]:
        raise HTTPException(status_code=403, detail="Role not authorized to resolve tickets")
        
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    ticket.status = "Resolved"
    
    audit = AuditHistory(
        ticket_id=ticket.id,
        actor_id=current_user.id,
        action="TICKET_RESOLVED",
        new_value="Ticket resolved by support agent"
    )
    db.add(audit)
    db.commit()
    return {"detail": f"Ticket {ticket_id} resolved"}

@router.get("/{ticket_id}/duplicates")
def check_ticket_duplicates(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
        
    duplicates = SearchService.find_duplicates(ticket.title, ticket.description, db)
    # Filter out target ticket itself
    matches = [{"ticket_id": t.id, "title": t.title, "similarity": float(sim)} for t, sim in duplicates if t.id != ticket.id]
    return matches
