import numpy as np
from app.domain.models.models import Ticket, KnowledgeBase
from sqlalchemy.orm import Session
from typing import List, Tuple

class SearchService:
    @staticmethod
    def get_mock_embedding(text: str) -> np.ndarray:
        """
        Generates a deterministic pseudo-embedding based on string character values.
        Since we want this solution dependency-free and compatible with Sqlite/Postgres out of the box,
        we use custom hash embeddings mapped to a 128-dimensional unit vector.
        """
        np.random.seed(sum(ord(c) for c in text) % 99999)
        vec = np.random.randn(128)
        norm = np.linalg.norm(vec)
        return vec / norm if norm > 0 else vec

    @classmethod
    def find_duplicates(cls, title: str, description: str, db: Session, threshold: float = 0.75) -> List[Tuple[Ticket, float]]:
        """
        Searches through existing database tickets and returns items exceeding the cosine similarity threshold.
        """
        target_vec = cls.get_mock_embedding(title + " " + description)
        tickets = db.query(Ticket).filter(Ticket.status != "Closed").all()
        duplicates = []
        
        for ticket in tickets:
            ticket_text = ticket.title + " " + ticket.description
            ticket_vec = cls.get_mock_embedding(ticket_text)
            
            # Calculate cosine similarity
            similarity = np.dot(target_vec, ticket_vec)
            if similarity > threshold:
                duplicates.append((ticket, similarity))
                
        # Sort by similarity descending
        duplicates.sort(key=lambda x: x[1], reverse=True)
        return duplicates[:5]

    @classmethod
    def search_kb(cls, query: str, db: Session) -> List[Tuple[KnowledgeBase, float]]:
        """
        Perform vector-like search over knowledge base articles.
        """
        query_vec = cls.get_mock_embedding(query)
        kb_articles = db.query(KnowledgeBase).all()
        matches = []
        
        for article in kb_articles:
            article_text = article.title + " " + article.content
            article_vec = cls.get_mock_embedding(article_text)
            
            similarity = np.dot(query_vec, article_vec)
            matches.append((article, similarity))
            
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches[:3]
