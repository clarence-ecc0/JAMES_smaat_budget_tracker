"""
Test script for Email and SMS verification
Run this to test the notification service independently
"""
import os
import sys

# Set dev mode for testing
os.environ['DEV_MODE'] = 'true'

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.notifications import (
    send_verification,
    validate_email_format,
    validate_phone_format,
    format_phone_number
)


def test_email_validation():
    """Test email format validation"""
    print("\n" + "="*60)
    print("Testing Email Validation")
    print("="*60)
    
    test_emails = [
        ("user@example.com", True),
        ("test.user+tag@domain.co.uk", True),
        ("invalid.email", False),
        ("@example.com", False),
        ("user@", False),
    ]
    
    for email, expected in test_emails:
        result = validate_email_format(email)
        status = "✅ PASS" if result == expected else "❌ FAIL"
        print(f"{status}: {email} -> {result}")


def test_phone_validation():
    """Test phone number format validation"""
    print("\n" + "="*60)
    print("Testing Phone Number Validation")
    print("="*60)
    
    test_phones = [
        ("+2348012345678", True),  # Nigeria
        ("+14155552671", True),     # US
        ("+447700900123", True),    # UK
        ("08012345678", False),     # Missing +
        ("+123", False),            # Too short
        ("invalid", False),         # Not a number
    ]
    
    for phone, expected in test_phones:
        result = validate_phone_format(phone)
        status = "✅ PASS" if result == expected else "❌ FAIL"
        print(f"{status}: {phone} -> {result}")


def test_phone_formatting():
    """Test phone number formatting"""
    print("\n" + "="*60)
    print("Testing Phone Number Formatting")
    print("="*60)
    
    test_cases = [
        ("08012345678", "234", "+2348012345678"),  # Nigeria local
        ("+2348012345678", "234", "+2348012345678"), # Already formatted
        ("8012345678", "234", "+2348012345678"),   # Without leading 0
    ]
    
    for phone, country_code, expected in test_cases:
        result = format_phone_number(phone, country_code)
        status = "✅ PASS" if result == expected else "❌ FAIL"
        print(f"{status}: {phone} ({country_code}) -> {result}")


def test_email_sending():
    """Test email verification sending (DEV MODE)"""
    print("\n" + "="*60)
    print("Testing Email Verification (DEV MODE)")
    print("="*60)
    
    test_email = "test@example.com"
    test_code = "123456"
    
    result = send_verification(test_email, "email", test_code)
    
    if result["success"]:
        print(f"✅ Email verification sent successfully")
        print(f"📧 To: {test_email}")
        print(f"🔢 Code: {test_code}")
        print(f"💬 Message: {result.get('message')}")
    else:
        print(f"❌ Failed to send email: {result.get('error')}")


def test_sms_sending():
    """Test SMS verification sending (DEV MODE)"""
    print("\n" + "="*60)
    print("Testing SMS Verification (DEV MODE)")
    print("="*60)
    
    test_phone = "+2348012345678"
    test_code = "654321"
    
    result = send_verification(test_phone, "phone", test_code)
    
    if result["success"]:
        print(f"✅ SMS verification sent successfully")
        print(f"📱 To: {test_phone}")
        print(f"🔢 Code: {test_code}")
        print(f"💬 Message: {result.get('message')}")
    else:
        print(f"❌ Failed to send SMS: {result.get('error')}")


def test_production_config():
    """Check production configuration"""
    print("\n" + "="*60)
    print("Checking Production Configuration")
    print("="*60)
    
    configs = {
        "EMAIL_USER": os.environ.get("EMAIL_USER"),
        "EMAIL_PASSWORD": os.environ.get("EMAIL_PASSWORD"),
        "TWILIO_ACCOUNT_SID": os.environ.get("TWILIO_ACCOUNT_SID"),
        "TWILIO_AUTH_TOKEN": os.environ.get("TWILIO_AUTH_TOKEN"),
        "TWILIO_PHONE_NUMBER": os.environ.get("TWILIO_PHONE_NUMBER"),
        "DEV_MODE": os.environ.get("DEV_MODE", "true"),
    }
    
    print("\n📋 Environment Variables:")
    for key, value in configs.items():
        if value:
            masked = value[:4] + "*" * (len(value) - 4) if len(value) > 4 else "***"
            print(f"  ✅ {key}: {masked}")
        else:
            print(f"  ❌ {key}: Not set")
    
    print("\n💡 To enable production mode:")
    print("  1. Set EMAIL_USER and EMAIL_PASSWORD for email")
    print("  2. Set TWILIO credentials for SMS")
    print("  3. Set DEV_MODE=false")
    print("  4. See VERIFICATION_SETUP.md for detailed instructions")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 smaat tracker - Verification System Test Suite")
    print("="*60)
    
    test_email_validation()
    test_phone_validation()
    test_phone_formatting()
    test_email_sending()
    test_sms_sending()
    test_production_config()
    
    print("\n" + "="*60)
    print("✅ Test Suite Complete")
    print("="*60)
    print("\n📖 For production setup, see VERIFICATION_SETUP.md\n")


if __name__ == "__main__":
    main()
