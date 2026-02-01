"""
User preferences service
"""
import logging
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from app.models.schemas import UserPreferences, UserPreferencesBase
from app.models.database import UserPreferences as DBUserPreferences

logger = logging.getLogger(__name__)


class PreferenceService:
    """Service for user preferences operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_preferences(self, email: str) -> Optional[UserPreferences]:
        """
        Get user preferences by email
        """
        try:
            db_prefs = self.db.query(DBUserPreferences).filter(
                DBUserPreferences.email == email
            ).first()
            
            if db_prefs:
                return self._convert_db_to_schema(db_prefs)
            return None
            
        except Exception as e:
            logger.error(f"Error getting user preferences for {email}: {str(e)}")
            return None
    
    def create_user_preferences(self, preferences: UserPreferencesBase) -> UserPreferences:
        """
        Create new user preferences
        """
        try:
            db_prefs = DBUserPreferences(
                email=preferences.email,
                phone=preferences.phone,
                address=preferences.address,
                search_radius_miles=preferences.search_radius_miles,
                deal_types=[dt.value for dt in preferences.deal_types],
                healthy_preference=preferences.healthy_preference.value,
                email_notifications=preferences.email_notifications,
                sms_notifications=preferences.sms_notifications,
                notification_frequency=preferences.notification_frequency.value,
                preferred_stores=preferences.preferred_stores,
                favorite_items=preferences.favorite_items
            )
            
            self.db.add(db_prefs)
            self.db.commit()
            self.db.refresh(db_prefs)
            
            logger.info(f"Created preferences for user {preferences.email}")
            return self._convert_db_to_schema(db_prefs)
            
        except Exception as e:
            logger.error(f"Error creating user preferences: {str(e)}")
            self.db.rollback()
            raise
    
    def update_user_preferences(
        self, 
        email: str, 
        preferences: UserPreferencesBase
    ) -> Optional[UserPreferences]:
        """
        Update existing user preferences
        """
        try:
            db_prefs = self.db.query(DBUserPreferences).filter(
                DBUserPreferences.email == email
            ).first()
            
            if not db_prefs:
                return None
            
            # Update fields
            db_prefs.phone = preferences.phone
            db_prefs.address = preferences.address
            db_prefs.search_radius_miles = preferences.search_radius_miles
            db_prefs.deal_types = [dt.value for dt in preferences.deal_types]
            db_prefs.healthy_preference = preferences.healthy_preference.value
            db_prefs.email_notifications = preferences.email_notifications
            db_prefs.sms_notifications = preferences.sms_notifications
            db_prefs.notification_frequency = preferences.notification_frequency.value
            db_prefs.preferred_stores = preferences.preferred_stores
            db_prefs.favorite_items = preferences.favorite_items
            db_prefs.updated_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(db_prefs)
            
            logger.info(f"Updated preferences for user {email}")
            return self._convert_db_to_schema(db_prefs)
            
        except Exception as e:
            logger.error(f"Error updating user preferences for {email}: {str(e)}")
            self.db.rollback()
            return None
    
    def delete_user_preferences(self, email: str) -> bool:
        """
        Delete user preferences
        """
        try:
            db_prefs = self.db.query(DBUserPreferences).filter(
                DBUserPreferences.email == email
            ).first()
            
            if not db_prefs:
                return False
            
            self.db.delete(db_prefs)
            self.db.commit()
            
            logger.info(f"Deleted preferences for user {email}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting user preferences for {email}: {str(e)}")
            self.db.rollback()
            return False
    
    def add_favorite_item(self, email: str, item: str) -> bool:
        """
        Add an item to user's favorites
        """
        try:
            db_prefs = self.db.query(DBUserPreferences).filter(
                DBUserPreferences.email == email
            ).first()
            
            if not db_prefs:
                return False
            
            if item not in db_prefs.favorite_items:
                db_prefs.favorite_items.append(item)
                db_prefs.updated_at = datetime.utcnow()
                self.db.commit()
                
                logger.info(f"Added '{item}' to favorites for user {email}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error adding favorite item for {email}: {str(e)}")
            self.db.rollback()
            return False
    
    def remove_favorite_item(self, email: str, item: str) -> bool:
        """
        Remove an item from user's favorites
        """
        try:
            db_prefs = self.db.query(DBUserPreferences).filter(
                DBUserPreferences.email == email
            ).first()
            
            if not db_prefs:
                return False
            
            if item in db_prefs.favorite_items:
                db_prefs.favorite_items.remove(item)
                db_prefs.updated_at = datetime.utcnow()
                self.db.commit()
                
                logger.info(f"Removed '{item}' from favorites for user {email}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error removing favorite item for {email}: {str(e)}")
            self.db.rollback()
            return False
    
    def _convert_db_to_schema(self, db_prefs: DBUserPreferences) -> UserPreferences:
        """
        Convert database model to Pydantic schema
        """
        from app.models.schemas import DealType, HealthyOption, NotificationFrequency
        
        return UserPreferences(
            id=db_prefs.id,
            email=db_prefs.email,
            phone=db_prefs.phone,
            address=db_prefs.address,
            search_radius_miles=db_prefs.search_radius_miles,
            deal_types=[DealType(dt) for dt in db_prefs.deal_types],
            healthy_preference=HealthyOption(db_prefs.healthy_preference),
            email_notifications=db_prefs.email_notifications,
            sms_notifications=db_prefs.sms_notifications,
            notification_frequency=NotificationFrequency(db_prefs.notification_frequency),
            preferred_stores=db_prefs.preferred_stores,
            favorite_items=db_prefs.favorite_items,
            created_at=db_prefs.created_at,
            updated_at=db_prefs.updated_at
        )
