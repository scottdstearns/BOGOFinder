#!/usr/bin/env python3
"""
Test Gmail SMTP functionality
"""
import asyncio
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings

async def test_gmail_config():
    """Test Gmail configuration"""
    
    print("🔍 Gmail Configuration Check:")
    print(f"Email Service: {settings.EMAIL_SERVICE}")
    print(f"Gmail Username: {settings.GMAIL_USERNAME}")
    print(f"Gmail App Password Configured: {'✅ Yes' if settings.GMAIL_APP_PASSWORD else '❌ No'}")
    print(f"From Email: {settings.FROM_EMAIL}")
    
    if settings.EMAIL_SERVICE == "gmail" and settings.GMAIL_USERNAME and settings.GMAIL_APP_PASSWORD:
        print("\n✅ Gmail SMTP is properly configured!")
        print("\nTo test email sending, update your .env file with:")
        print("1. Your Gmail username")
        print("2. Your Gmail App Password")
        print("3. Then run: venv/bin/python test_notifications.py")
        return True
    else:
        print("\n❌ Gmail SMTP not configured. Please:")
        print("1. Add GMAIL_USERNAME to .env")
        print("2. Add GMAIL_APP_PASSWORD to .env") 
        print("3. Set EMAIL_SERVICE=gmail in .env")
        return False

if __name__ == "__main__":
    asyncio.run(test_gmail_config())
