import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from app.core.database import Base

class Department(Base):
    __tablename__ = "departments"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    code = Column(String(20), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    
    users = relationship("User", back_populates="department")
    tickets = relationship("Ticket", back_populates="department")

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(String(50), default="Employee", nullable=False) # Employee, Support Engineer, Admin
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    department = relationship("Department", back_populates="users")
    assigned_tickets = relationship("Ticket", foreign_keys="[Ticket.assigned_engineer_id]", back_populates="assigned_engineer")
    created_tickets = relationship("Ticket", foreign_keys="[Ticket.creator_id]", back_populates="creator")
    comments = relationship("Comment", back_populates="author")

class Ticket(Base):
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_engineer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    status = Column(String(50), default="Submitted", nullable=False) # Submitted, In Progress, Pending User, Resolved, Closed
    priority = Column(String(50), default="Low", nullable=False) # Low, Medium, High, Critical
    category = Column(String(100), nullable=True) # Network, Hardware, Software, etc.
    ai_confidence = Column(Float, default=0.0)
    sentiment = Column(String(50), nullable=True)
    root_cause = Column(Text, nullable=True)
    suggested_resolution = Column(Text, nullable=True)
    sla_deadline = Column(DateTime, nullable=True)
    escalated = Column(Boolean, default=False)
    screenshot_url = Column(String(255), nullable=True)
    version_id = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    department = relationship("Department", back_populates="tickets")
    creator = relationship("User", foreign_keys=[creator_id], back_populates="created_tickets")
    assigned_engineer = relationship("User", foreign_keys=[assigned_engineer_id], back_populates="assigned_tickets")
    comments = relationship("Comment", back_populates="ticket")
    audit_history = relationship("AuditHistory", back_populates="ticket")
    sla_monitor = relationship("SLAMonitor", back_populates="ticket", uselist=False)

class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    body = Column(Text, nullable=False)
    is_internal = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    ticket = relationship("Ticket", back_populates="comments")
    author = relationship("User", back_populates="comments")

class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)
    tags = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class AuditHistory(Base):
    __tablename__ = "audit_history"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    actor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    ticket = relationship("Ticket", back_populates="audit_history")

class SLAMonitor(Base):
    __tablename__ = "sla_monitors"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    sla_deadline = Column(DateTime, nullable=False)
    warning_sent = Column(Boolean, default=False, nullable=False)
    is_breached = Column(Boolean, default=False, nullable=False)
    escalation_level = Column(Integer, default=0, nullable=False)
    
    ticket = relationship("Ticket", back_populates="sla_monitor")

class AutomationRule(Base):
    __tablename__ = "automation_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    trigger_event = Column(String(50), nullable=False) # on_create, on_sla_warn, etc.
    conditions = Column(Text, nullable=False) # JSON format string
    actions = Column(Text, nullable=False) # JSON format string
    is_active = Column(Boolean, default=True, nullable=False)
