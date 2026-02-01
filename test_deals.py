#!/usr/bin/env python3
"""
Test script to debug deal search functionality
"""
import asyncio
import logging
from app.services.location_service import LocationService
from app.services.deal_service import DealService
from app.db.database import SessionLocal

# Enable logging
logging.basicConfig(level=logging.INFO)

async def test_deal_search():
    # Create database session
    db = SessionLocal()
    
    try:
        # Test location service
        location_service = LocationService()
        deal_service = DealService(db)
        
        address = '3050 Cirrus Drive, Cocoa FL 32926'
        print(f'Testing full deal search pipeline for: {address}')
        
        # Get nearby stores
        stores = await location_service.find_nearby_stores(address, radius_miles=6, store_chains=['Publix'])
        print(f'\nFound {len(stores)} stores')
        
        for store in stores:
            print(f'  - {store.name} ({store.distance_miles} mi)')
        
        if stores:
            # Search for deals
            print(f'\nSearching for deals at {len(stores)} stores...')
            deals = await deal_service.search_deals(
                stores=stores,
                deal_types=None,
                healthy_only=None,
                items=None
            )
            
            print(f'\nFound {len(deals)} deals:')
            for i, deal in enumerate(deals[:5]):  # Show first 5 deals
                print(f'  {i+1}. {deal.title}')
                print(f'     Store: {deal.store.name} ({deal.store.distance_miles} mi)')
                print(f'     Savings: ${deal.savings:.2f}')
                print(f'     Healthy: {deal.is_healthy}')
                print(f'     Type: {deal.deal_type}')
                print()
                
            if len(deals) > 5:
                print(f'     ... and {len(deals) - 5} more deals')
                
        else:
            print('No stores found!')
            
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(test_deal_search())
