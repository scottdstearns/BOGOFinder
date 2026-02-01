"""
Pydantic models/schemas for API requests and responses
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field
from enum import Enum


class DealType(str, Enum):
    """Types of deals"""
    BOGO = "bogo"
    SALE = "sale"
    CLEARANCE = "clearance"


class NotificationFrequency(str, Enum):
    """Notification frequency options"""
    REALTIME = "realtime"
    DAILY = "daily"
    WEEKLY = "weekly"
    MANUAL = "manual"


class HealthyOption(str, Enum):
    """Healthy food filtering options"""
    ALL = "all"
    HEALTHY_ONLY = "healthy_only"
    EXCLUDE_UNHEALTHY = "exclude_unhealthy"


class StoreBase(BaseModel):
    """Base store model"""
    name: str
    chain: str
    address: str
    latitude: float
    longitude: float
    distance_miles: Optional[float] = None


class Store(StoreBase):
    """Store model with ID"""
    id: int
    
    class Config:
        from_attributes = True


class DealBase(BaseModel):
    """Base deal model"""
    title: str
    description: Optional[str] = None
    original_price: Optional[float] = None
    sale_price: Optional[float] = None
    savings: Optional[float] = None
    deal_type: DealType
    is_healthy: Optional[bool] = None
    category: Optional[str] = None
    brand: Optional[str] = None
    valid_until: Optional[datetime] = None


class Deal(DealBase):
    """Deal model with ID and store info"""
    id: int
    store_id: int
    store: Store
    found_at: datetime
    
    class Config:
        from_attributes = True


class UserPreferencesBase(BaseModel):
    """Base user preferences model"""
    email: EmailStr
    phone: Optional[str] = None
    address: str
    search_radius_miles: int = Field(default=6, ge=1, le=50)
    deal_types: List[DealType] = Field(default=[DealType.BOGO])
    healthy_preference: HealthyOption = HealthyOption.ALL
    email_notifications: bool = True
    sms_notifications: bool = False
    notification_frequency: NotificationFrequency = NotificationFrequency.REALTIME
    preferred_stores: List[str] = Field(default=["Publix"])
    favorite_items: List[str] = Field(default_factory=list)


class UserPreferences(UserPreferencesBase):
    """User preferences with ID"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class SearchRequest(BaseModel):
    """Deal search request"""
    location: Optional[str] = None
    radius_miles: Optional[int] = Field(default=6, ge=1, le=50)
    deal_types: Optional[List[DealType]] = None
    healthy_only: Optional[bool] = None
    stores: Optional[List[str]] = None
    items: Optional[List[str]] = None


class SearchResponse(BaseModel):
    """Deal search response"""
    deals: List[Deal]
    stores_searched: List[Store]
    search_params: SearchRequest
    total_deals: int
    total_savings: Optional[float] = None


class NotificationRequest(BaseModel):
    """Notification sending request"""
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    deals: List[Deal]
    subject: Optional[str] = None
    message: Optional[str] = None


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str
    service: str
    timestamp: datetime = Field(default_factory=datetime.now)
