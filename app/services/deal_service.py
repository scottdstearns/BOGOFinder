"""
Deal service for managing deal operations
"""
import logging
from datetime import datetime, timedelta
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.schemas import Deal, Store, DealType
from app.models.database import Deal as DBDeal, Store as DBStore
from app.scrapers.publix_scraper import PublixScraper

logger = logging.getLogger(__name__)


class DealService:
    """Service for deal-related operations"""
    
    def __init__(self, db: Session):
        self.db = db
        self.publix_scraper = PublixScraper()
    
    async def search_deals(
        self,
        stores: List[Store],
        deal_types: Optional[List[DealType]] = None,
        healthy_only: Optional[bool] = None,
        items: Optional[List[str]] = None
    ) -> List[Deal]:
        """
        Search for deals across multiple stores with filtering
        """
        try:
            all_deals = []
            
            # Get deals for each store
            for store in stores:
                store_deals = await self.publix_scraper.scrape_deals_for_store(store)
                all_deals.extend(store_deals)
            
            # Apply filters
            filtered_deals = self._filter_deals(
                deals=all_deals,
                deal_types=deal_types,
                healthy_only=healthy_only,
                items=items
            )
            
            # Sort by savings (highest first)
            filtered_deals.sort(key=lambda x: x.savings or 0, reverse=True)
            
            logger.info(f"Found {len(filtered_deals)} deals after filtering")
            return filtered_deals
            
        except Exception as e:
            logger.error(f"Error searching deals: {str(e)}")
            return []
    
    def _filter_deals(
        self,
        deals: List[Deal],
        deal_types: Optional[List[DealType]] = None,
        healthy_only: Optional[bool] = None,
        items: Optional[List[str]] = None
    ) -> List[Deal]:
        """
        Filter deals based on criteria
        """
        filtered = deals
        
        # Filter by deal type
        if deal_types:
            filtered = [deal for deal in filtered if deal.deal_type in deal_types]
        
        # Filter by healthy preference
        if healthy_only is True:
            filtered = [deal for deal in filtered if deal.is_healthy is True]
        elif healthy_only is False:
            filtered = [deal for deal in filtered if deal.is_healthy is not True]
        
        # Filter by specific items
        if items:
            item_keywords = [item.lower() for item in items]
            filtered = [
                deal for deal in filtered
                if any(
                    keyword in deal.title.lower() or 
                    (deal.description and keyword in deal.description.lower())
                    for keyword in item_keywords
                )
            ]
        
        return filtered
    
    def get_recent_deals(
        self,
        limit: int = 50,
        store_chain: Optional[str] = None,
        deal_type: Optional[str] = None
    ) -> List[Deal]:
        """
        Get recent deals from database
        """
        try:
            query = self.db.query(DBDeal).join(DBStore)
            
            if store_chain:
                query = query.filter(DBStore.chain == store_chain)
            
            if deal_type:
                query = query.filter(DBDeal.deal_type == deal_type)
            
            # Get deals from last 7 days
            week_ago = datetime.now() - timedelta(days=7)
            query = query.filter(DBDeal.found_at >= week_ago)
            
            deals = query.order_by(DBDeal.found_at.desc()).limit(limit).all()
            
            # Convert to Pydantic models
            return [self._convert_db_deal_to_schema(deal) for deal in deals]
            
        except Exception as e:
            logger.error(f"Error getting recent deals: {str(e)}")
            return []
    
    def get_deal_by_id(self, deal_id: int) -> Optional[Deal]:
        """
        Get a specific deal by ID
        """
        try:
            deal = self.db.query(DBDeal).filter(DBDeal.id == deal_id).first()
            if deal:
                return self._convert_db_deal_to_schema(deal)
            return None
        except Exception as e:
            logger.error(f"Error getting deal {deal_id}: {str(e)}")
            return None
    
    async def refresh_deals_for_stores(self, stores: List[Store]) -> int:
        """
        Refresh deals for given stores and save to database
        """
        try:
            total_deals = 0
            
            for store in stores:
                # Get fresh deals from scraper
                deals = await self.publix_scraper.scrape_deals_for_store(store)
                
                # Save deals to database
                for deal in deals:
                    self._save_deal_to_db(deal)
                
                total_deals += len(deals)
            
            self.db.commit()
            logger.info(f"Refreshed {total_deals} deals for {len(stores)} stores")
            return total_deals
            
        except Exception as e:
            logger.error(f"Error refreshing deals: {str(e)}")
            self.db.rollback()
            return 0
    
    def _save_deal_to_db(self, deal: Deal) -> None:
        """
        Save a deal to the database
        """
        try:
            # Check if deal already exists (avoid duplicates)
            existing = self.db.query(DBDeal).filter(
                DBDeal.title == deal.title,
                DBDeal.store_id == deal.store_id
            ).first()
            
            if existing:
                # Update existing deal
                existing.description = deal.description
                existing.original_price = deal.original_price
                existing.sale_price = deal.sale_price
                existing.savings = deal.savings
                existing.valid_until = deal.valid_until
                existing.found_at = deal.found_at
            else:
                # Create new deal
                db_deal = DBDeal(
                    store_id=deal.store_id,
                    title=deal.title,
                    description=deal.description,
                    original_price=deal.original_price,
                    sale_price=deal.sale_price,
                    savings=deal.savings,
                    deal_type=deal.deal_type.value,
                    is_healthy=deal.is_healthy,
                    category=deal.category,
                    brand=deal.brand,
                    valid_until=deal.valid_until,
                    found_at=deal.found_at
                )
                self.db.add(db_deal)
                
        except Exception as e:
            logger.error(f"Error saving deal to database: {str(e)}")
    
    def _convert_db_deal_to_schema(self, db_deal: DBDeal) -> Deal:
        """
        Convert database deal to Pydantic schema
        """
        # Convert store
        store = Store(
            id=db_deal.store.id,
            name=db_deal.store.name,
            chain=db_deal.store.chain,
            address=db_deal.store.address,
            latitude=db_deal.store.latitude,
            longitude=db_deal.store.longitude,
            distance_miles=db_deal.store.distance_miles
        )
        
        return Deal(
            id=db_deal.id,
            store_id=db_deal.store_id,
            store=store,
            title=db_deal.title,
            description=db_deal.description,
            original_price=db_deal.original_price,
            sale_price=db_deal.sale_price,
            savings=db_deal.savings,
            deal_type=DealType(db_deal.deal_type),
            is_healthy=db_deal.is_healthy,
            category=db_deal.category,
            brand=db_deal.brand,
            valid_until=db_deal.valid_until,
            found_at=db_deal.found_at
        )
