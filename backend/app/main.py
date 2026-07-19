from fastapi import FastAPI, Depends, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import Base, engine, SessionLocal
from app.domain.models.models import Department, User, KnowledgeBase
from app.core.security import get_password_hash
from app.routers.v1 import auth, tickets, kb, admin
from app.services.ai_service import AIService

def create_seed_data():
    db = SessionLocal()
    try:
        # Create departments
        depts = [
            Department(name="Helpdesk Support", code="HELPDESK", description="Tier 1 standard assistance"),
            Department(name="Network Operations", code="NETWORK", description="Switches, VPNs, routing, and access controls"),
            Department(name="Cloud Operations", code="CLOUD", description="DevOps, AWS, and GCP cloud systems"),
            Department(name="Database Administration", code="DBA", description="PostgreSQL, schema queries, performance"),
            Department(name="Security & Compliance", code="SECURITY", description="SIEM, threat intelligence, identity firewall"),
        ]
        for d in depts:
            if not db.query(Department).filter(Department.code == d.code).first():
                db.add(d)
        db.commit()
        
        # Create default users
        helpdesk_dept = db.query(Department).filter(Department.code == "HELPDESK").first()
        
        users = [
            User(email="admin@enterprise.com", hashed_password=get_password_hash("AdminPass123"), full_name="System Administrator", role="Admin", department_id=helpdesk_dept.id),
            User(email="engineer@enterprise.com", hashed_password=get_password_hash("EngPass123"), full_name="Devin Agent", role="Support Engineer", department_id=helpdesk_dept.id),
            User(email="employee@enterprise.com", hashed_password=get_password_hash("EmpPass123"), full_name="John Doe", role="Employee", department_id=helpdesk_dept.id)
        ]
        for u in users:
            if not db.query(User).filter(User.email == u.email).first():
                db.add(u)
        db.commit()
        
        # Create KB articles
        kb_articles = [
            KnowledgeBase(title="How to Connect to Enterprise VPN", content="To connect to the enterprise VPN, open Cisco AnyConnect. Set host to gateway.enterprise.com, use your SSO login credentials, and approve the Duo push request.", category="Network", tags="vpn,anyconnect,remote"),
            KnowledgeBase(title="Resetting Active Directory Password", content="Go to password.enterprise.com, enter your primary email, complete the two-factor authentication challenge, and select your new password.", category="Software", tags="password,active directory,sso"),
            KnowledgeBase(title="PostgreSQL Local Access Port Refusal", content="Ensure postgresql.conf listener is configured: listen_addresses = '*'. Verify pg_hba.conf permits host connections and firewalls do not block port 5432.", category="Database", tags="database,postgresql,port")
        ]
        for k in kb_articles:
            if not db.query(KnowledgeBase).filter(KnowledgeBase.title == k.title).first():
                db.add(k)
        db.commit()
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database models on startup
    Base.metadata.create_all(bind=engine)
    create_seed_data()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Set CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple API router structure
api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(tickets.router)
api_router.include_router(kb.router)
api_router.include_router(admin.router)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def read_root():
    return {"message": "AI Intelligent Ticket Automation REST Server Active"}

# Simple Chat Endpoint for assistant sidebar
@app.get("/api/v1/chat")
async def chat_assistant(message: str):
    response = await AIService.chat_troubleshoot(message, [])
    return {"reply": response}
