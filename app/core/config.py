"""
Configuration settings for BOGO Finder
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "BOGO Finder"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./bogo_finder.db")
    
    # Email Service (SendGrid - optional)
    SENDGRID_API_KEY: Optional[str] = os.getenv("SENDGRID_API_KEY")
    
    # Gmail SMTP (alternative to SendGrid)
    GMAIL_USERNAME: Optional[str] = os.getenv("GMAIL_USERNAME")
    GMAIL_APP_PASSWORD: Optional[str] = os.getenv("GMAIL_APP_PASSWORD")
    
    # Email settings
    FROM_EMAIL: str = os.getenv("FROM_EMAIL", "noreply@bogofinder.com")
    EMAIL_SERVICE: str = os.getenv("EMAIL_SERVICE", "gmail")  # "gmail" or "sendgrid"
    
    # SMS Service (Twilio)
    TWILIO_ACCOUNT_SID: Optional[str] = os.getenv("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN: Optional[str] = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_PHONE_NUMBER: Optional[str] = os.getenv("TWILIO_PHONE_NUMBER")
    
    # Default User Configuration (MVP)
    DEFAULT_EMAIL: str = os.getenv("DEFAULT_EMAIL", "naokostearns1010@gmail.com")
    DEFAULT_PHONE: str = os.getenv("DEFAULT_PHONE", "+19549955691")
    DEFAULT_ADDRESS: str = os.getenv("DEFAULT_ADDRESS", "3050 Cirrus Drive, Cocoa FL 32926")
    DEFAULT_SEARCH_RADIUS_MILES: int = int(os.getenv("DEFAULT_SEARCH_RADIUS_MILES", "6"))
    
    # Development
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
    RELOAD: bool = os.getenv("RELOAD", "true").lower() == "true"
    
    # Rate Limiting
    MAX_REQUESTS_PER_MINUTE: int = 60
    
    # Scraping Settings
    REQUEST_TIMEOUT: int = 30
    MAX_RETRIES: int = 3
    DELAY_BETWEEN_REQUESTS: float = 1.0
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
