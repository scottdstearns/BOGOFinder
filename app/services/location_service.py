"""
Location service for finding nearby stores
"""
import logging
from typing import List, Optional
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
from sqlalchemy.orm import Session
from app.models.schemas import Store
from app.models.database import Store as DBStore

logger = logging.getLogger(__name__)


class LocationService:
    """Service for location-based operations"""
    
    def __init__(self):
        self.geolocator = Nominatim(user_agent="bogo-finder")
        
        # Predefined Publix locations in Cocoa, FL area for MVP
        self.publix_locations = [
            {
                "name": "Publix Super Market at Cocoa Village",
                "address": "300 N Cocoa Blvd, Cocoa, FL 32922",
                "latitude": 28.3858,
                "longitude": -80.7365
            },
            {
                "name": "Publix Super Market at Merritt Square",
                "address": "777 E Merritt Island Cswy, Merritt Island, FL 32952",
                "latitude": 28.3419,
                "longitude": -80.6736
            },
            {
                "name": "Publix Super Market at Wickham Commons",
                "address": "1775 W Wickham Rd, West Melbourne, FL 32904",
                "latitude": 28.0431,
                "longitude": -80.7081
            },
            {
                "name": "Publix Super Market at Palm Bay",
                "address": "1020 Malabar Rd NE, Palm Bay, FL 32907",
                "latitude": 28.0345,
                "longitude": -80.6634
            },
            {
                "name": "Publix Super Market at Rockledge",
                "address": "905 Barnes Blvd, Rockledge, FL 32955",
                "latitude": 28.3564,
                "longitude": -80.7581
            }
        ]
    
    async def find_nearby_stores(
        self,
        address: str,
        radius_miles: int = 6,
        store_chains: Optional[List[str]] = None
    ) -> List[Store]:
        """
        Find stores within radius of given address
        """
        try:
            # Try to geocode the exact address first
            location = self.geolocator.geocode(address)
            
            if not location:
                # If exact address fails, try to extract city/state/zip and try again
                logger.warning(f"Could not geocode exact address: {address}")
                
                # Extract city, state from address for fallback
                parts = address.split(",")
                if len(parts) >= 2:
                    # Try with city and state only
                    fallback_address = ",".join(parts[-2:]).strip()
                    logger.info(f"Trying fallback address: {fallback_address}")
                    location = self.geolocator.geocode(fallback_address)
                
                if not location:
                    # Final fallback - use Cocoa, FL coordinates if this is a Cocoa address
                    if "cocoa" in address.lower() and "fl" in address.lower():
                        logger.info("Using fallback coordinates for Cocoa, FL")
                        location = type('Location', (), {
                            'latitude': 28.3556635,
                            'longitude': -80.7325345,
                            'address': 'Cocoa, FL (approximated)'
                        })()
                    else:
                        logger.error(f"Could not geocode any form of address: {address}")
                        return []
            
            user_coords = (location.latitude, location.longitude)
            logger.info(f"Using coordinates: {user_coords} for address: {getattr(location, 'address', address)}")
            nearby_stores = []
            
            # For MVP, we'll use predefined Publix locations
            if not store_chains or "Publix" in store_chains:
                for i, store_data in enumerate(self.publix_locations):
                    store_coords = (store_data["latitude"], store_data["longitude"])
                    distance = geodesic(user_coords, store_coords).miles
                    
                    if distance <= radius_miles:
                        store = Store(
                            id=i + 1,
                            name=store_data["name"],
                            chain="Publix",
                            address=store_data["address"],
                            latitude=store_data["latitude"],
                            longitude=store_data["longitude"],
                            distance_miles=round(distance, 2)
                        )
                        nearby_stores.append(store)
            
            # Sort by distance
            nearby_stores.sort(key=lambda x: x.distance_miles or 0)
            
            logger.info(f"Found {len(nearby_stores)} stores within {radius_miles} miles of {address}")
            return nearby_stores
            
        except Exception as e:
            logger.error(f"Error finding nearby stores: {str(e)}")
            return []
    
    def get_all_stores(self, chain: Optional[str] = None, limit: int = 100, db: Session = None) -> List[Store]:
        """
        Get all stores from database with optional filtering
        """
        try:
            if db:
                query = db.query(DBStore)
                if chain:
                    query = query.filter(DBStore.chain == chain)
                stores = query.limit(limit).all()
                
                return [
                    Store(
                        id=store.id,
                        name=store.name,
                        chain=store.chain,
                        address=store.address,
                        latitude=store.latitude,
                        longitude=store.longitude,
                        distance_miles=store.distance_miles
                    )
                    for store in stores
                ]
            else:
                # Return predefined stores for MVP
                stores = []
                for i, store_data in enumerate(self.publix_locations):
                    if not chain or chain.lower() == "publix":
                        store = Store(
                            id=i + 1,
                            name=store_data["name"],
                            chain="Publix",
                            address=store_data["address"],
                            latitude=store_data["latitude"],
                            longitude=store_data["longitude"]
                        )
                        stores.append(store)
                
                return stores[:limit]
                
        except Exception as e:
            logger.error(f"Error getting all stores: {str(e)}")
            return []
    
    def get_store_by_id(self, store_id: int, db: Session) -> Optional[Store]:
        """
        Get a specific store by ID
        """
        try:
            if db:
                store = db.query(DBStore).filter(DBStore.id == store_id).first()
                if store:
                    return Store(
                        id=store.id,
                        name=store.name,
                        chain=store.chain,
                        address=store.address,
                        latitude=store.latitude,
                        longitude=store.longitude,
                        distance_miles=store.distance_miles
                    )
            else:
                # Get from predefined stores for MVP
                if 1 <= store_id <= len(self.publix_locations):
                    store_data = self.publix_locations[store_id - 1]
                    return Store(
                        id=store_id,
                        name=store_data["name"],
                        chain="Publix",
                        address=store_data["address"],
                        latitude=store_data["latitude"],
                        longitude=store_data["longitude"]
                    )
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting store by ID {store_id}: {str(e)}")
            return None
