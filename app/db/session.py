"""
Database session management.
"""
from sqlalchemy.orm import Session
from app.db.base import SessionLocal


def get_db() -> Session:
    """
    Dependency for getting database session.
    Yields a database session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
