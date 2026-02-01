from fastapi import APIRouter
from app.api.v1 import auth, channels, messages, campaigns

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(channels.router, prefix="/channels", tags=["channels"])
api_router.include_router(messages.router, prefix="/messages", tags=["messages"])
api_router.include_router(campaigns.router, prefix="/campaigns", tags=["campaigns"])
