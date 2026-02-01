"""
Stores API endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.schemas import Store
from app.services.location_service import LocationService

router = APIRouter()


@router.get("/nearby", response_model=List[Store])
async def get_nearby_stores(
    address: str = Query(..., description="Address to search from"),
    radius_miles: int = Query(default=6, ge=1, le=50),
    store_chains: Optional[List[str]] = Query(default=["Publix"]),
    db: Session = Depends(get_db)
):
    """
    Find stores near a given address
    """
    try:
        location_service = LocationService()
        stores = await location_service.find_nearby_stores(
            address=address,
            radius_miles=radius_miles,
            store_chains=store_chains
        )
        return stores
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error finding nearby stores: {str(e)}")


@router.get("/", response_model=List[Store])
async def get_all_stores(
    chain: Optional[str] = Query(default=None),
    limit: int = Query(default=100, le=500),
    db: Session = Depends(get_db)
):
    """
    Get all stores with optional filtering by chain
    """
    try:
        location_service = LocationService()
        stores = location_service.get_all_stores(chain=chain, limit=limit, db=db)
        return stores
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting stores: {str(e)}")


@router.get("/{store_id}", response_model=Store)
async def get_store(store_id: int, db: Session = Depends(get_db)):
    """
    Get a specific store by ID
    """
    try:
        location_service = LocationService()
        store = location_service.get_store_by_id(store_id, db)
        if not store:
            raise HTTPException(status_code=404, detail="Store not found")
        return store
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting store: {str(e)}")


@router.get("/chains/supported")
async def get_supported_chains():
    """
    Get list of supported store chains
    """
    return {
        "supported_chains": [
            "Publix",
            "Walmart",
            "Target", 
            "Winn-Dixie",
            "Kroger"
        ],
        "primary_chain": "Publix",
        "note": "MVP focuses on Publix with plans to expand to other chains"
    }
