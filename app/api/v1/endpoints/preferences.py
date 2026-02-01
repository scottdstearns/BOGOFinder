"""
User preferences API endpoints
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.schemas import UserPreferences, UserPreferencesBase
from app.services.preference_service import PreferenceService

router = APIRouter()


@router.get("/", response_model=UserPreferences)
async def get_user_preferences(
    email: str = "naokostearns1010@gmail.com",  # Default for MVP
    db: Session = Depends(get_db)
):
    """
    Get user preferences (MVP: single user)
    """
    try:
        preference_service = PreferenceService(db)
        preferences = preference_service.get_user_preferences(email)
        
        if not preferences:
            # Create default preferences for MVP user
            default_preferences = UserPreferencesBase(
                email=email,
                phone="+19549955691",
                address="3050 Cirrus Drive, Cocoa FL 32926",
                search_radius_miles=6,
                favorite_items=[
                    "Good coffee beans",
                    "Publix brand butter", 
                    "Coconut Milk or Soy Milk",
                    "Blueberries",
                    "Paper towels",
                    "Publix brand Toilet papers",
                    "Chicken or beef broth",
                    "Pyrex containers",
                    "Meats and produces"
                ]
            )
            preferences = preference_service.create_user_preferences(default_preferences)
        
        return preferences
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting preferences: {str(e)}")


@router.post("/", response_model=UserPreferences)
async def create_user_preferences(
    preferences: UserPreferencesBase,
    db: Session = Depends(get_db)
):
    """
    Create new user preferences
    """
    try:
        preference_service = PreferenceService(db)
        return preference_service.create_user_preferences(preferences)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating preferences: {str(e)}")


@router.put("/", response_model=UserPreferences)
async def update_user_preferences(
    preferences: UserPreferencesBase,
    email: str = "naokostearns1010@gmail.com",  # Default for MVP
    db: Session = Depends(get_db)
):
    """
    Update user preferences
    """
    try:
        preference_service = PreferenceService(db)
        updated_preferences = preference_service.update_user_preferences(email, preferences)
        if not updated_preferences:
            raise HTTPException(status_code=404, detail="User preferences not found")
        return updated_preferences
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating preferences: {str(e)}")


@router.delete("/")
async def delete_user_preferences(
    email: str = "naokostearns1010@gmail.com",  # Default for MVP
    db: Session = Depends(get_db)
):
    """
    Delete user preferences
    """
    try:
        preference_service = PreferenceService(db)
        success = preference_service.delete_user_preferences(email)
        if not success:
            raise HTTPException(status_code=404, detail="User preferences not found")
        return {"message": "User preferences deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting preferences: {str(e)}")


@router.get("/favorite-items", response_model=List[str])
async def get_favorite_items(
    email: str = "naokostearns1010@gmail.com",  # Default for MVP
    db: Session = Depends(get_db)
):
    """
    Get user's favorite items list
    """
    try:
        preference_service = PreferenceService(db)
        preferences = preference_service.get_user_preferences(email)
        if not preferences:
            return []
        return preferences.favorite_items
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting favorite items: {str(e)}")


@router.post("/favorite-items")
async def add_favorite_item(
    item: str,
    email: str = "naokostearns1010@gmail.com",  # Default for MVP
    db: Session = Depends(get_db)
):
    """
    Add an item to user's favorites
    """
    try:
        preference_service = PreferenceService(db)
        success = preference_service.add_favorite_item(email, item)
        if not success:
            raise HTTPException(status_code=404, detail="User preferences not found")
        return {"message": f"Added '{item}' to favorite items"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding favorite item: {str(e)}")


@router.delete("/favorite-items")
async def remove_favorite_item(
    item: str,
    email: str = "naokostearns1010@gmail.com",  # Default for MVP
    db: Session = Depends(get_db)
):
    """
    Remove an item from user's favorites
    """
    try:
        preference_service = PreferenceService(db)
        success = preference_service.remove_favorite_item(email, item)
        if not success:
            raise HTTPException(status_code=404, detail="User preferences not found or item not in favorites")
        return {"message": f"Removed '{item}' from favorite items"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error removing favorite item: {str(e)}")
