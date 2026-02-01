"""
SQLAlchemy database models
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.db.database import Base


class Store(Base):
    """Store database model"""
    __tablename__ = "stores"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    chain = Column(String, nullable=False, index=True)
    address = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    distance_miles = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    deals = relationship("Deal", back_populates="store")


class Deal(Base):
    """Deal database model"""
    __tablename__ = "deals"
    
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    original_price = Column(Float, nullable=True)
    sale_price = Column(Float, nullable=True)
    savings = Column(Float, nullable=True)
    deal_type = Column(String, nullable=False, index=True)  # bogo, sale, clearance
    is_healthy = Column(Boolean, nullable=True)
    category = Column(String, nullable=True, index=True)
    brand = Column(String, nullable=True)
    valid_until = Column(DateTime, nullable=True)
    found_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    store = relationship("Store", back_populates="deals")


class UserPreferences(Base):
    """User preferences database model"""
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, nullable=False, unique=True, index=True)
    phone = Column(String, nullable=True)
    address = Column(String, nullable=False)
    search_radius_miles = Column(Integer, default=6)
    deal_types = Column(JSON, default=["bogo"])  # List of deal types
    healthy_preference = Column(String, default="all")  # all, healthy_only, exclude_unhealthy
    email_notifications = Column(Boolean, default=True)
    sms_notifications = Column(Boolean, default=False)
    notification_frequency = Column(String, default="realtime")  # realtime, daily, weekly, manual
    preferred_stores = Column(JSON, default=["Publix"])  # List of store chains
    favorite_items = Column(JSON, default=[])  # List of favorite items
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
