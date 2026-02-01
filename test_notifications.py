#!/usr/bin/env python3
"""
Test notification services directly
"""
import asyncio
import logging
import sys
import os

# Add current directory to path to import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.notification_service import NotificationService
from app.models.schemas import Deal, Store, DealType
from app.core.config import settings
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_notifications():
    """Test both email and SMS notifications"""
    
    # Check if API keys are configured
    logger.info(f"SendGrid API Key configured: {bool(settings.SENDGRID_API_KEY)}")
    logger.info(f"Twilio Account SID configured: {bool(settings.TWILIO_ACCOUNT_SID)}")
    logger.info(f"Twilio Auth Token configured: {bool(settings.TWILIO_AUTH_TOKEN)}")
    logger.info(f"Twilio Phone Number: {settings.TWILIO_PHONE_NUMBER}")
    logger.info(f"From Email: {settings.FROM_EMAIL}")
    
    # Create notification service
    notification_service = NotificationService()
    
    # Create test data
    test_store = Store(
        id=1,
        name="Publix Super Market at Cocoa Village",
        chain="Publix",
        address="300 N Cocoa Blvd, Cocoa, FL 32922",
        latitude=28.3858,
        longitude=-80.7365,
        distance_miles=2.1
    )
    
    test_deal = Deal(
        id=1,
        store_id=1,
        store=test_store,
        title="Test BOGO Deal - Organic Coffee Beans",
        description="Buy One Get One Free on Premium Organic Coffee Beans",
        original_price=12.99,
        sale_price=6.50,
        savings=6.49,
        deal_type=DealType.BOGO,
        is_healthy=True,
        category="Beverages",
        brand="Publix",
        found_at=datetime.now()
    )
    
    deals = [test_deal]
    
    # Test email
    logger.info("Testing email notification...")
    email_result = await notification_service.send_email_notification(
        email=settings.DEFAULT_EMAIL,
        deals=deals,
        subject="Test BOGO Finder Email",
        custom_message="This is a test email to verify BOGO Finder notifications are working."
    )
    logger.info(f"Email result: {email_result}")
    
    # Test SMS
    logger.info("Testing SMS notification...")
    sms_result = await notification_service.send_sms_notification(
        phone=settings.DEFAULT_PHONE,
        deals=deals,
        custom_message="Test BOGO Finder SMS notification."
    )
    logger.info(f"SMS result: {sms_result}")
    
    return email_result, sms_result

if __name__ == "__main__":
    try:
        email_result, sms_result = asyncio.run(test_notifications())
        
        print("\n" + "="*50)
        print("NOTIFICATION TEST RESULTS")
        print("="*50)
        print(f"Email sent successfully: {email_result}")
        print(f"SMS sent successfully: {sms_result}")
        
        if email_result and sms_result:
            print("\n✅ Both email and SMS notifications are working!")
            print("Check your email and phone for the test messages.")
        elif email_result:
            print("\n⚠️  Email working, but SMS failed.")
        elif sms_result:
            print("\n⚠️  SMS working, but email failed.")
        else:
            print("\n❌ Both email and SMS failed.")
            print("Check your API keys in the .env file.")
        
    except Exception as e:
        print(f"\n❌ Error testing notifications: {e}")
        logger.exception("Error during notification test")
