"""
Deals API endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.schemas import Deal, SearchRequest, SearchResponse
from app.services.deal_service import DealService
from app.services.location_service import LocationService

router = APIRouter()


@router.post("/search", response_model=SearchResponse)
async def search_deals(
    search_request: SearchRequest,
    db: Session = Depends(get_db)
):
    """
    Search for deals based on location and preferences
    """
    try:
        deal_service = DealService(db)
        location_service = LocationService()
        
        # Use default location if not provided
        location = search_request.location or "3050 Cirrus Drive, Cocoa FL 32926"
        
        # Get nearby stores
        stores = await location_service.find_nearby_stores(
            address=location,
            radius_miles=search_request.radius_miles or 6,
            store_chains=search_request.stores or ["Publix"]
        )
        
        if not stores:
            return SearchResponse(
                deals=[],
                stores_searched=[],
                search_params=search_request,
                total_deals=0
            )
        
        # Search for deals at these stores
        deals = await deal_service.search_deals(
            stores=stores,
            deal_types=search_request.deal_types,
            healthy_only=search_request.healthy_only,
            items=search_request.items
        )
        
        total_savings = sum(deal.savings or 0 for deal in deals)
        
        return SearchResponse(
            deals=deals,
            stores_searched=stores,
            search_params=search_request,
            total_deals=len(deals),
            total_savings=total_savings
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching deals: {str(e)}")


@router.get("/", response_model=List[Deal])
async def get_recent_deals(
    limit: int = Query(default=50, le=100),
    store_chain: Optional[str] = Query(default=None),
    deal_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db)
):
    """
    Get recent deals with optional filtering
    """
    try:
        deal_service = DealService(db)
        deals = deal_service.get_recent_deals(
            limit=limit,
            store_chain=store_chain,
            deal_type=deal_type
        )
        return deals
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting deals: {str(e)}")


@router.get("/{deal_id}", response_model=Deal)
async def get_deal(deal_id: int, db: Session = Depends(get_db)):
    """
    Get a specific deal by ID
    """
    try:
        deal_service = DealService(db)
        deal = deal_service.get_deal_by_id(deal_id)
        if not deal:
            raise HTTPException(status_code=404, detail="Deal not found")
        return deal
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting deal: {str(e)}")


@router.post("/refresh")
async def refresh_deals(
    location: Optional[str] = Query(default="3050 Cirrus Drive, Cocoa FL 32926"),
    radius_miles: int = Query(default=6),
    stores: Optional[List[str]] = Query(default=["Publix"]),
    db: Session = Depends(get_db)
):
    """
    Manually trigger a refresh of deals from stores
    """
    try:
        deal_service = DealService(db)
        location_service = LocationService()
        
        # Get nearby stores
        nearby_stores = await location_service.find_nearby_stores(
            address=location,
            radius_miles=radius_miles,
            store_chains=stores
        )
        
        # Refresh deals for these stores
        refreshed_count = await deal_service.refresh_deals_for_stores(nearby_stores)
        
        return {
            "message": f"Successfully refreshed deals for {len(nearby_stores)} stores",
            "stores_updated": len(nearby_stores),
            "deals_found": refreshed_count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error refreshing deals: {str(e)}")
