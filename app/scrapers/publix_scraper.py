"""
Publix website scraper for BOGO deals and sales
"""
import logging
import re
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import requests
from bs4 import BeautifulSoup
from app.models.schemas import Deal, Store, DealType

logger = logging.getLogger(__name__)


class PublixScraper:
    """Scraper for Publix weekly ads and deals"""
    
    def __init__(self):
        self.base_url = "https://www.publix.com"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # Healthy food categories and keywords
        self.healthy_keywords = {
            "produce", "organic", "fresh", "fruit", "vegetable", "salad", "broccoli", 
            "spinach", "kale", "berries", "blueberries", "lean", "fish", "salmon",
            "chicken breast", "turkey", "whole grain", "quinoa", "brown rice",
            "nuts", "almonds", "greek yogurt", "low fat", "unsweetened", "natural"
        }
        
        # Unhealthy keywords to exclude when filtering
        self.unhealthy_keywords = {
            "soda", "candy", "cookies", "chips", "ice cream", "cake", "donut",
            "fried", "processed", "sugary", "artificial", "high sodium"
        }
    
    async def scrape_deals_for_store(self, store: Store) -> List[Deal]:
        """
        Scrape deals for a specific Publix store
        For MVP, we'll return mock data that represents typical BOGO deals
        """
        try:
            logger.info(f"Scraping deals for {store.name}")
            
            # For MVP, return realistic mock BOGO deals
            # In production, this would scrape the actual Publix website
            mock_deals = self._get_mock_bogo_deals(store)
            
            logger.info(f"Found {len(mock_deals)} deals for {store.name}")
            return mock_deals
            
        except Exception as e:
            logger.error(f"Error scraping deals for {store.name}: {str(e)}")
            return []
    
    def _get_mock_bogo_deals(self, store: Store) -> List[Deal]:
        """
        Generate realistic mock BOGO deals for MVP testing
        This simulates what we'd get from scraping the Publix website
        """
        base_deals = [
            {
                "title": "Publix Premium Coffee Beans - BOGO",
                "description": "Buy One Get One Free on Publix Premium Coffee Beans (12 oz bags)",
                "original_price": 8.99,
                "sale_price": 4.50,
                "category": "Beverages",
                "brand": "Publix",
                "is_healthy": True,
                "keywords": ["coffee", "beans"]
            },
            {
                "title": "Publix Butter - BOGO",
                "description": "Buy One Get One Free on Publix Brand Butter (1 lb)",
                "original_price": 4.49,
                "sale_price": 2.25,
                "category": "Dairy",
                "brand": "Publix",
                "is_healthy": True,
                "keywords": ["butter", "dairy"]
            },
            {
                "title": "Silk Coconut Milk - BOGO",
                "description": "Buy One Get One Free on Silk Coconut Milk (64 fl oz)",
                "original_price": 3.99,
                "sale_price": 2.00,
                "category": "Dairy Alternatives",
                "brand": "Silk",
                "is_healthy": True,
                "keywords": ["coconut", "milk", "dairy-free"]
            },
            {
                "title": "Fresh Blueberries - BOGO",
                "description": "Buy One Get One Free on Fresh Blueberries (1 pint containers)",
                "original_price": 4.99,
                "sale_price": 2.50,
                "category": "Produce",
                "brand": "Fresh",
                "is_healthy": True,
                "keywords": ["blueberries", "fruit", "fresh"]
            },
            {
                "title": "Bounty Paper Towels - BOGO",
                "description": "Buy One Get One Free on Bounty Paper Towels (6-pack)",
                "original_price": 12.99,
                "sale_price": 6.50,
                "category": "Household",
                "brand": "Bounty",
                "is_healthy": False,
                "keywords": ["paper", "towels", "household"]
            },
            {
                "title": "Publix Toilet Paper - BOGO",
                "description": "Buy One Get One Free on Publix Brand Toilet Paper (12-pack)",
                "original_price": 8.99,
                "sale_price": 4.50,
                "category": "Household",
                "brand": "Publix",
                "is_healthy": False,
                "keywords": ["toilet", "paper", "household"]
            },
            {
                "title": "Swanson Chicken Broth - BOGO",
                "description": "Buy One Get One Free on Swanson Chicken Broth (32 fl oz)",
                "original_price": 2.49,
                "sale_price": 1.25,
                "category": "Pantry",
                "brand": "Swanson",
                "is_healthy": True,
                "keywords": ["chicken", "broth", "cooking"]
            },
            {
                "title": "Pyrex Storage Containers - 50% Off",
                "description": "50% Off Pyrex Glass Storage Container Sets",
                "original_price": 24.99,
                "sale_price": 12.50,
                "category": "Kitchen",
                "brand": "Pyrex",
                "is_healthy": False,
                "keywords": ["pyrex", "containers", "storage"],
                "deal_type": "sale"
            },
            {
                "title": "Perdue Chicken Breast - BOGO",
                "description": "Buy One Get One Free on Perdue Boneless Chicken Breast (per lb)",
                "original_price": 6.99,
                "sale_price": 3.50,
                "category": "Meat",
                "brand": "Perdue",
                "is_healthy": True,
                "keywords": ["chicken", "breast", "meat", "protein"]
            },
            {
                "title": "Fresh Produce Mix - BOGO",
                "description": "Buy One Get One Free on Selected Fresh Vegetables and Fruits",
                "original_price": 3.99,
                "sale_price": 2.00,
                "category": "Produce",
                "brand": "Fresh",
                "is_healthy": True,
                "keywords": ["produce", "vegetables", "fruits", "fresh"]
            }
        ]
        
        deals = []
        valid_until = datetime.now() + timedelta(days=7)  # Deals valid for a week
        
        for i, deal_data in enumerate(base_deals):
            deal_type = DealType.BOGO if deal_data.get("deal_type") != "sale" else DealType.SALE
            savings = deal_data["original_price"] - deal_data["sale_price"]
            
            # Create unique ID combining store ID and deal index
            unique_id = f"{store.id}_{i + 1}"
            
            deal = Deal(
                id=unique_id,
                store_id=store.id,
                store=store,
                title=deal_data["title"],
                description=deal_data["description"],
                original_price=deal_data["original_price"],
                sale_price=deal_data["sale_price"],
                savings=savings,
                deal_type=deal_type,
                is_healthy=deal_data["is_healthy"],
                category=deal_data["category"],
                brand=deal_data["brand"],
                valid_until=valid_until,
                found_at=datetime.now()
            )
            deals.append(deal)
        
        return deals
    
    def _is_healthy_item(self, title: str, description: str = "", category: str = "") -> bool:
        """
        Determine if an item is considered healthy based on keywords
        """
        text = f"{title} {description} {category}".lower()
        
        # Check for healthy keywords
        has_healthy = any(keyword in text for keyword in self.healthy_keywords)
        
        # Check for unhealthy keywords
        has_unhealthy = any(keyword in text for keyword in self.unhealthy_keywords)
        
        # If it has healthy keywords and no unhealthy ones, consider it healthy
        if has_healthy and not has_unhealthy:
            return True
        
        # Special cases for common grocery items
        if any(word in text for word in ["produce", "organic", "fresh fruit", "fresh vegetable"]):
            return True
        
        if any(word in text for word in ["candy", "soda", "chips", "cookies"]):
            return False
        
        # Default to neutral (not specifically healthy or unhealthy)
        return False
    
    def _extract_price(self, price_text: str) -> Optional[float]:
        """
        Extract price from text using regex
        """
        try:
            # Look for price patterns like $X.XX or X.XX
            price_match = re.search(r'\$?(\d+\.\d{2})', price_text)
            if price_match:
                return float(price_match.group(1))
            return None
        except:
            return None
