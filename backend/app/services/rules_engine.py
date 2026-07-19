import json
from app.domain.models.models import Ticket, Department, User, SLAMonitor
from sqlalchemy.orm import Session

class RulesEngine:
    @staticmethod
    def evaluate_routing_rules(ticket: Ticket, db: Session):
        """
        Evaluate deterministic rules for routing.
        Rules Engine will route based on AI prediction OR keyword matching.
        """
        # Assign to Cloud Team if category is Cloud or Infrastructure
        if ticket.category in ["Cloud", "Infrastructure"]:
            dept = db.query(Department).filter(Department.code == "CLOUD").first()
            if dept:
                ticket.department_id = dept.id
        
        # Assign to Security Team if category is Security OR priority is Critical and title contains security terms
        elif ticket.category == "Security" or (ticket.priority == "Critical" and "hack" in ticket.title.lower()):
            dept = db.query(Department).filter(Department.code == "SECURITY").first()
            if dept:
                ticket.department_id = dept.id
                
        # Assign to DBA if category is Database
        elif ticket.category == "Database":
            dept = db.query(Department).filter(Department.code == "DBA").first()
            if dept:
                ticket.department_id = dept.id

        # Default fallback to Helpdesk if unrouted
        if not ticket.department_id:
            dept = db.query(Department).filter(Department.code == "HELPDESK").first()
            if dept:
                ticket.department_id = dept.id
        
        db.commit()

    @staticmethod
    def calculate_sla(ticket: Ticket, db: Session):
        """
        Calculates SLA response times based on priority levels:
        Critical: 1 hour
        High: 4 hours
        Medium: 24 hours
        Low: 72 hours
        """
        import datetime
        hours = {"Critical": 1, "High": 4, "Medium": 24, "Low": 72}
        duration = hours.get(ticket.priority, 72)
        
        deadline = datetime.datetime.utcnow() + datetime.timedelta(hours=duration)
        ticket.sla_deadline = deadline
        
        # Create corresponding SLAMonitor entry
        sla = db.query(SLAMonitor).filter(SLAMonitor.ticket_id == ticket.id).first()
        if not sla:
            sla = SLAMonitor(ticket_id=ticket.id, sla_deadline=deadline)
            db.add(sla)
        else:
            sla.sla_deadline = deadline
            sla.is_breached = False
            sla.warning_sent = False
        
        db.commit()
