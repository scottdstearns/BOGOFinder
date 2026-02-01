"""
Main API router for v1 endpoints
"""
from fastapi import APIRouter
from app.api.v1.endpoints import deals, stores, preferences, notifications

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(deals.router, prefix="/deals", tags=["deals"])
api_router.include_router(stores.router, prefix="/stores", tags=["stores"])
api_router.include_router(preferences.router, prefix="/preferences", tags=["preferences"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
