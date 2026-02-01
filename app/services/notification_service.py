"""
Notification service for email and SMS
"""
import logging
import os
from typing import List, Optional
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiosmtplib
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from twilio.rest import Client
from app.models.schemas import Deal
from app.core.config import settings

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for sending notifications via email and SMS"""
    
    def __init__(self):
        # Determine email service to use
        self.email_service = settings.EMAIL_SERVICE.lower()
        
        # Initialize SendGrid (if using)
        if self.email_service == "sendgrid" and settings.SENDGRID_API_KEY:
            self.sendgrid_client = SendGridAPIClient(api_key=settings.SENDGRID_API_KEY)
            logger.info("Using SendGrid for email service")
        else:
            self.sendgrid_client = None
        
        # Initialize Gmail SMTP (if using)
        if self.email_service == "gmail" and settings.GMAIL_USERNAME and settings.GMAIL_APP_PASSWORD:
            self.gmail_configured = True
            logger.info("Using Gmail SMTP for email service")
        else:
            self.gmail_configured = False
            if self.email_service == "gmail":
                logger.warning("Gmail SMTP credentials not configured")
        
        # Initialize Twilio
        if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN:
            self.twilio_client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        else:
            self.twilio_client = None
            logger.warning("Twilio credentials not configured")
    
    async def send_email_notification(
        self,
        email: str,
        deals: List[Deal],
        subject: Optional[str] = None,
        custom_message: Optional[str] = None
    ) -> bool:
        """
        Send email notification with deals
        """
        try:
            if not deals:
                logger.info("No deals to send in email")
                return True
            
            # Generate email content
            subject = subject or f"🛒 {len(deals)} Great BOGO Deals Found Near You!"
            html_content = self._generate_email_html(deals, custom_message)
            plain_content = self._generate_email_text(deals, custom_message)
            
            # Send via appropriate service
            if self.email_service == "gmail" and self.gmail_configured:
                return await self._send_gmail_smtp(email, subject, html_content, plain_content)
            elif self.email_service == "sendgrid" and self.sendgrid_client:
                return await self._send_sendgrid(email, subject, html_content, plain_content)
            else:
                logger.error("No email service configured - cannot send email")
                return False
                
        except Exception as e:
            logger.error(f"Error sending email to {email}: {str(e)}")
            return False
    
    async def send_sms_notification(
        self,
        phone: str,
        deals: List[Deal],
        custom_message: Optional[str] = None
    ) -> bool:
        """
        Send SMS notification with deals (healthy items only)
        """
        try:
            if not self.twilio_client:
                logger.error("Twilio not configured - cannot send SMS")
                return False
            
            if not deals:
                logger.info("No deals to send in SMS")
                return True
            
            # Generate SMS content
            sms_content = self._generate_sms_text(deals, custom_message)
            
            # Send SMS
            message = self.twilio_client.messages.create(
                body=sms_content,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone
            )
            
            logger.info(f"SMS sent successfully to {phone}. SID: {message.sid}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending SMS to {phone}: {str(e)}")
            return False
    
    def _generate_email_html(self, deals: List[Deal], custom_message: Optional[str] = None) -> str:
        """
        Generate HTML email content
        """
        total_savings = sum(deal.savings or 0 for deal in deals)
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: #2e7d32; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }}
                .deal {{ border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 8px; background: #f9f9f9; }}
                .deal-title {{ font-weight: bold; color: #2e7d32; font-size: 18px; }}
                .deal-price {{ color: #d32f2f; font-weight: bold; }}
                .store-info {{ color: #666; font-size: 14px; }}
                .savings {{ background: #4caf50; color: white; padding: 5px 10px; border-radius: 4px; display: inline-block; }}
                .healthy {{ background: #8bc34a; color: white; padding: 2px 8px; border-radius: 12px; font-size: 12px; }}
                .footer {{ text-align: center; padding: 20px; color: #666; font-size: 14px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🛒 BOGO Finder Deals</h1>
                    <p>Found {len(deals)} great deals near you!</p>
                    <p><strong>Total Potential Savings: ${total_savings:.2f}</strong></p>
                </div>
        """
        
        if custom_message:
            html += f'<div style="padding: 15px; background: #e3f2fd; margin: 10px 0; border-radius: 8px;"><p>{custom_message}</p></div>'
        
        for deal in deals:
            healthy_badge = '<span class="healthy">Healthy</span>' if deal.is_healthy else ''
            
            html += f"""
                <div class="deal">
                    <div class="deal-title">{deal.title} {healthy_badge}</div>
                    <div class="store-info">📍 {deal.store.name} ({deal.store.distance_miles:.1f} miles)</div>
                    <p>{deal.description or ''}</p>
                    <div class="deal-price">
                        Original: ${deal.original_price:.2f} → Sale: ${deal.sale_price:.2f}
                        <span class="savings">Save ${deal.savings:.2f}</span>
                    </div>
                    <div style="margin-top: 8px; font-size: 14px; color: #666;">
                        Category: {deal.category or 'N/A'} | Brand: {deal.brand or 'N/A'}
                    </div>
                </div>
            """
        
        html += """
                <div class="footer">
                    <p>Happy shopping! 🛍️</p>
                    <p><small>This email was sent by BOGO Finder. To update your preferences, visit our website.</small></p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _generate_email_text(self, deals: List[Deal], custom_message: Optional[str] = None) -> str:
        """
        Generate plain text email content
        """
        total_savings = sum(deal.savings or 0 for deal in deals)
        
        text = f"🛒 BOGO Finder Deals - {len(deals)} deals found!\n"
        text += f"Total Potential Savings: ${total_savings:.2f}\n\n"
        
        if custom_message:
            text += f"{custom_message}\n\n"
        
        for i, deal in enumerate(deals, 1):
            healthy_indicator = "🥗 " if deal.is_healthy else ""
            text += f"{i}. {healthy_indicator}{deal.title}\n"
            text += f"   📍 {deal.store.name} ({deal.store.distance_miles:.1f} miles)\n"
            text += f"   💰 ${deal.original_price:.2f} → ${deal.sale_price:.2f} (Save ${deal.savings:.2f})\n"
            text += f"   📦 {deal.category or 'N/A'} | {deal.brand or 'N/A'}\n\n"
        
        text += "Happy shopping! 🛍️\n"
        text += "BOGO Finder"
        
        return text
    
    def _generate_sms_text(self, deals: List[Deal], custom_message: Optional[str] = None) -> str:
        """
        Generate SMS content (shorter format, healthy items only)
        """
        if not deals:
            return "No healthy BOGO deals found today."
        
        # Limit to top 3 deals for SMS
        top_deals = deals[:3]
        
        text = f"🛒 {len(deals)} BOGO deals found!\n\n"
        
        if custom_message:
            text += f"{custom_message}\n\n"
        
        for deal in top_deals:
            text += f"🥗 {deal.title}\n"
            text += f"📍 {deal.store.name}\n"
            text += f"💰 Save ${deal.savings:.2f}\n\n"
        
        if len(deals) > 3:
            text += f"...and {len(deals) - 3} more deals!\n"
        
        text += "Check email for full list. Happy shopping! 🛍️"
        
        # SMS has 160 character limit for single message, 1600 for concatenated
        if len(text) > 1500:
            # Truncate if too long
            text = text[:1450] + "...\nCheck email for full list!"
        
        return text
    
    async def _send_gmail_smtp(self, to_email: str, subject: str, html_content: str, plain_content: str) -> bool:
        """
        Send email via Gmail SMTP
        """
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = settings.GMAIL_USERNAME
            message["To"] = to_email
            
            # Add text and HTML parts
            text_part = MIMEText(plain_content, "plain")
            html_part = MIMEText(html_content, "html")
            
            message.attach(text_part)
            message.attach(html_part)
            
            # Send via Gmail SMTP
            await aiosmtplib.send(
                message,
                hostname="smtp.gmail.com",
                port=587,
                start_tls=True,
                username=settings.GMAIL_USERNAME,
                password=settings.GMAIL_APP_PASSWORD,
            )
            
            logger.info(f"Email sent successfully via Gmail SMTP to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email via Gmail SMTP to {to_email}: {str(e)}")
            return False
    
    async def _send_sendgrid(self, to_email: str, subject: str, html_content: str, plain_content: str) -> bool:
        """
        Send email via SendGrid
        """
        try:
            # Create email
            message = Mail(
                from_email=settings.FROM_EMAIL,
                to_emails=to_email,
                subject=subject,
                html_content=html_content,
                plain_text_content=plain_content
            )
            
            # Send email
            response = self.sendgrid_client.send(message)
            
            if response.status_code == 202:
                logger.info(f"Email sent successfully via SendGrid to {to_email}")
                return True
            else:
                logger.error(f"Failed to send email via SendGrid. Status: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending email via SendGrid to {to_email}: {str(e)}")
            return False
