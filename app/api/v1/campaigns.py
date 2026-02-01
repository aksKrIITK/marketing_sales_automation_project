"""
Campaign routes (placeholder for future implementation).
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.core.deps import get_current_active_user

router = APIRouter()


@router.get("")
async def list_campaigns(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List campaigns (placeholder)."""
    return {"message": "Campaign management coming soon"}
