from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

# --- Department ---
class DepartmentBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentOut(DepartmentBase):
    id: int
    class Config:
        from_attributes = True

# --- User ---
class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: str = "Employee" # Employee, Support Engineer, Admin
    department_id: Optional[int] = None

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True

# --- Comment ---
class CommentBase(BaseModel):
    body: str
    is_internal: bool = False

class CommentCreate(CommentBase):
    pass

class CommentOut(CommentBase):
    id: int
    ticket_id: int
    author_id: int
    created_at: datetime
    class Config:
        from_attributes = True

# --- Ticket ---
class TicketBase(BaseModel):
    title: str
    description: str
    screenshot_url: Optional[str] = None

class TicketCreate(TicketBase):
    pass

class TicketOut(TicketBase):
    id: int
    status: str
    priority: str
    category: Optional[str] = None
    ai_confidence: float
    sentiment: Optional[str] = None
    root_cause: Optional[str] = None
    suggested_resolution: Optional[str] = None
    sla_deadline: Optional[datetime] = None
    escalated: bool
    version_id: int
    created_at: datetime
    updated_at: datetime
    department: Optional[DepartmentOut] = None
    assigned_engineer: Optional[UserOut] = None
    creator: UserOut
    comments: List[CommentOut] = []
    class Config:
        from_attributes = True

# --- KnowledgeBase ---
class KBBase(BaseModel):
    title: str
    content: str
    category: str
    tags: Optional[str] = None

class KBCreate(KBBase):
    pass

class KBOut(KBBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True
