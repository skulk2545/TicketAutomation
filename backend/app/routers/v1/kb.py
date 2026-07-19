from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.domain.models.models import KnowledgeBase
from app.schemas.schemas import KBCreate, KBOut
from app.routers.deps import get_current_user, RoleChecker
from app.services.search_service import SearchService

router = APIRouter(prefix="/kb", tags=["Knowledge Base"])

@router.get("", response_model=List[KBOut])
def get_articles(db: Session = Depends(get_db)):
    return db.query(KnowledgeBase).all()

@router.post("", response_model=KBOut)
def create_article(
    article_in: KBCreate,
    current_user = Depends(RoleChecker(["Admin"])),
    db: Session = Depends(get_db)
):
    article = KnowledgeBase(
        title=article_in.title,
        content=article_in.content,
        category=article_in.category,
        tags=article_in.tags
    )
    db.add(article)
    db.commit()
    db.refresh(article)
    return article

@router.get("/search")
def search_kb(query: str, db: Session = Depends(get_db)):
    results = SearchService.search_kb(query, db)
    return [{"article": KBOut.model_validate(art), "similarity": float(sim)} for art, sim in results]
