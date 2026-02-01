"""
Notifications API endpoints
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.schemas import NotificationRequest, Deal
from app.services.notification_service import NotificationService

router = APIRouter()


@router.post("/send-email")
async def send_email_notification(
    background_tasks: BackgroundTasks,
    notification_request: NotificationRequest,
    db: Session = Depends(get_db)
):
    """
    Send email notification with deals
    """
    try:
        notification_service = NotificationService()
        
        # Use default email if not provided (MVP)
        email = notification_request.email or "naokostearns1010@gmail.com"
        
        # Send email in background
        background_tasks.add_task(
            notification_service.send_email_notification,
            email=email,
            deals=notification_request.deals,
            subject=notification_request.subject,
            custom_message=notification_request.message
        )
        
        return {
            "message": f"Email notification queued for {email}",
            "deals_count": len(notification_request.deals)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending email: {str(e)}")


@router.post("/send-sms")
async def send_sms_notification(
    background_tasks: BackgroundTasks,
    notification_request: NotificationRequest,
    db: Session = Depends(get_db)
):
    """
    Send SMS notification with deals (healthy items only)
    """
    try:
        notification_service = NotificationService()
        
        # Use default phone if not provided (MVP)
        phone = notification_request.phone or "+19549955691"
        
        # Filter for healthy deals only for SMS
        healthy_deals = [deal for deal in notification_request.deals if deal.is_healthy]
        
        if not healthy_deals:
            return {
                "message": "No healthy deals found for SMS notification",
                "deals_count": 0
            }
        
        # Send SMS in background
        background_tasks.add_task(
            notification_service.send_sms_notification,
            phone=phone,
            deals=healthy_deals,
            custom_message=notification_request.message
        )
        
        return {
            "message": f"SMS notification queued for {phone}",
            "healthy_deals_count": len(healthy_deals)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending SMS: {str(e)}")


@router.post("/send-both")
async def send_both_notifications(
    background_tasks: BackgroundTasks,
    notification_request: NotificationRequest,
    db: Session = Depends(get_db)
):
    """
    Send both email and SMS notifications
    """
    try:
        notification_service = NotificationService()
        
        # Use defaults if not provided (MVP)
        email = notification_request.email or "naokostearns1010@gmail.com"
        phone = notification_request.phone or "+19549955691"
        
        # Send email with all deals
        background_tasks.add_task(
            notification_service.send_email_notification,
            email=email,
            deals=notification_request.deals,
            subject=notification_request.subject,
            custom_message=notification_request.message
        )
        
        # Send SMS with healthy deals only
        healthy_deals = [deal for deal in notification_request.deals if deal.is_healthy]
        if healthy_deals:
            background_tasks.add_task(
                notification_service.send_sms_notification,
                phone=phone,
                deals=healthy_deals,
                custom_message=notification_request.message
            )
        
        return {
            "message": f"Notifications queued for {email} and {phone}",
            "email_deals_count": len(notification_request.deals),
            "sms_deals_count": len(healthy_deals)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending notifications: {str(e)}")


@router.post("/test")
async def test_notifications(
    background_tasks: BackgroundTasks,
    email: str = "naokostearns1010@gmail.com",
    phone: str = "+19549955691"
):
    """
    Send test notifications to verify services are working
    """
    try:
        notification_service = NotificationService()
        
        # Create test deal
        from app.models.schemas import Deal, Store, DealType
        from datetime import datetime
        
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
            title="Test BOGO Deal - Coffee Beans",
            description="Buy One Get One Free on Premium Coffee Beans",
            original_price=12.99,
            sale_price=6.50,
            savings=6.49,
            deal_type=DealType.BOGO,
            is_healthy=True,
            category="Beverages",
            brand="Publix",
            found_at=datetime.now()
        )
        
        # Send test notifications
        background_tasks.add_task(
            notification_service.send_email_notification,
            email=email,
            deals=[test_deal],
            subject="Test BOGO Finder Notification",
            custom_message="This is a test notification to verify your BOGO Finder setup."
        )
        
        background_tasks.add_task(
            notification_service.send_sms_notification,
            phone=phone,
            deals=[test_deal],
            custom_message="Test BOGO Finder SMS notification."
        )
        
        return {
            "message": f"Test notifications sent to {email} and {phone}",
            "test_deal": test_deal.title
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending test notifications: {str(e)}")
