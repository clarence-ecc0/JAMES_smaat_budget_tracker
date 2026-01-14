"""
Notification Service - Send verification codes via Email and SMS
"""
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client


# Email Configuration (Gmail SMTP)
EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_USER = os.environ.get("EMAIL_USER", "")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD", "")
EMAIL_FROM = os.environ.get("EMAIL_FROM", "smaat tracker <noreply@smaattracker.com>")

# Twilio Configuration
TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN", "")
TWILIO_PHONE_NUMBER = os.environ.get("TWILIO_PHONE_NUMBER", "")


def send_email_verification(email: str, verification_code: str) -> dict:
    """
    Send verification code via email
    
    Args:
        email: Recipient email address
        verification_code: 6-digit verification code
        
    Returns:
        dict: {"success": bool, "message": str, "error": str (optional)}
    """
    if not EMAIL_USER or not EMAIL_PASSWORD:
        return {
            "success": False,
            "error": "Email service not configured. Please set EMAIL_USER and EMAIL_PASSWORD environment variables."
        }
    
    try:
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = "₦ smaat tracker - Verify Your Email"
        message["From"] = EMAIL_FROM
        message["To"] = email
        
        # Email content
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background: linear-gradient(135deg, #1a0033 0%, #0a0015 100%);
                    color: #ffffff;
                    padding: 20px;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background: rgba(255, 255, 255, 0.05);
                    backdrop-filter: blur(10px);
                    border: 1px solid rgba(138, 43, 226, 0.3);
                    border-radius: 20px;
                    padding: 40px;
                }}
                .logo {{
                    font-size: 48px;
                    text-align: center;
                    margin-bottom: 20px;
                }}
                h1 {{
                    color: #a855f7;
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .code-box {{
                    background: rgba(138, 43, 226, 0.2);
                    border: 2px solid #a855f7;
                    border-radius: 10px;
                    padding: 20px;
                    text-align: center;
                    margin: 30px 0;
                }}
                .code {{
                    font-size: 36px;
                    font-weight: bold;
                    letter-spacing: 8px;
                    color: #a855f7;
                }}
                .info {{
                    text-align: center;
                    color: #d8b4fe;
                    margin-top: 20px;
                }}
                .warning {{
                    color: #fca5a5;
                    font-size: 14px;
                    text-align: center;
                    margin-top: 20px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="logo">₦</div>
                <h1>Welcome to smaat tracker!</h1>
                <p style="text-align: center; font-size: 16px;">
                    Thank you for signing up. To complete your registration, please enter the verification code below:
                </p>
                <div class="code-box">
                    <div class="code">{verification_code}</div>
                </div>
                <div class="info">
                    <p>This code will expire in 10 minutes.</p>
                    <p>If you didn't request this code, please ignore this email.</p>
                </div>
                <div class="warning">
                    <p>⚠️ Never share this code with anyone. smaat tracker will never ask for your verification code.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Plain text fallback
        text_content = f"""
        smaat tracker - Email Verification
        
        Welcome to smaat tracker!
        
        Your verification code is: {verification_code}
        
        This code will expire in 10 minutes.
        
        If you didn't request this code, please ignore this email.
        
        Never share this code with anyone.
        """
        
        # Attach both versions
        part1 = MIMEText(text_content, "plain")
        part2 = MIMEText(html_content, "html")
        message.attach(part1)
        message.attach(part2)
        
        # Send email
        with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_FROM, email, message.as_string())
        
        return {
            "success": True,
            "message": f"Verification code sent to {email}"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to send email: {str(e)}"
        }


def send_sms_verification(phone: str, verification_code: str) -> dict:
    """
    Send verification code via SMS using Twilio
    
    Args:
        phone: Recipient phone number (E.164 format, e.g., +2348012345678)
        verification_code: 6-digit verification code
        
    Returns:
        dict: {"success": bool, "message": str, "error": str (optional)}
    """
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN or not TWILIO_PHONE_NUMBER:
        return {
            "success": False,
            "error": "SMS service not configured. Please set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER environment variables."
        }
    
    try:
        # Ensure phone number is in E.164 format
        if not phone.startswith("+"):
            return {
                "success": False,
                "error": "Phone number must be in international format (e.g., +2348012345678)"
            }
        
        # Initialize Twilio client
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        # SMS message content
        message_body = f"""₦ smaat tracker

Your verification code is: {verification_code}

This code will expire in 10 minutes.

Never share this code with anyone."""
        
        # Send SMS
        message = client.messages.create(
            body=message_body,
            from_=TWILIO_PHONE_NUMBER,
            to=phone
        )
        
        return {
            "success": True,
            "message": f"Verification code sent to {phone}",
            "sms_sid": message.sid
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to send SMS: {str(e)}"
        }


def validate_email_format(email: str) -> bool:
    """Validate email format"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone_format(phone: str) -> bool:
    """Validate phone number format (E.164)"""
    import re
    # E.164 format: +[country code][subscriber number]
    # Example: +2348012345678 (Nigeria), +14155552671 (US)
    pattern = r'^\+[1-9]\d{1,14}$'
    return bool(re.match(pattern, phone))


def format_phone_number(phone: str, country_code: str = "234") -> str:
    """
    Format phone number to E.164 standard
    
    Args:
        phone: Phone number (can be various formats)
        country_code: Default country code (without +), default is Nigeria (234)
        
    Returns:
        str: Phone number in E.164 format
    """
    # Remove all non-digit characters
    digits = ''.join(filter(str.isdigit, phone))
    
    # If already has country code
    if phone.startswith("+"):
        return phone
    
    # Remove leading zero if present (common in local formats)
    if digits.startswith("0"):
        digits = digits[1:]
    
    # Add country code
    return f"+{country_code}{digits}"


# Development mode: Store codes in memory for testing
DEV_MODE = os.environ.get("DEV_MODE", "true").lower() == "true"
_dev_codes = {}


def send_verification(contact: str, auth_method: str, verification_code: str) -> dict:
    """
    Universal verification sender - routes to email or SMS
    
    Args:
        contact: Email or phone number
        auth_method: "email" or "phone"
        verification_code: 6-digit code
        
    Returns:
        dict: {"success": bool, "message": str, "error": str (optional)}
    """
    if DEV_MODE:
        # In development mode, just store the code and return success
        _dev_codes[contact] = verification_code
        print(f"\n{'='*60}")
        print(f"DEV MODE: Verification code for {contact}: {verification_code}")
        print(f"{'='*60}\n")
        return {
            "success": True,
            "message": f"[DEV MODE] Verification code: {verification_code}",
            "dev_mode": True
        }
    
    if auth_method == "email":
        if not validate_email_format(contact):
            return {"success": False, "error": "Invalid email format"}
        return send_email_verification(contact, verification_code)
    
    elif auth_method == "phone":
        # Format phone number
        formatted_phone = format_phone_number(contact)
        
        if not validate_phone_format(formatted_phone):
            return {
                "success": False,
                "error": "Invalid phone number. Use international format: +2348012345678"
            }
        
        return send_sms_verification(formatted_phone, verification_code)
    
    else:
        return {"success": False, "error": "Invalid authentication method"}


def get_dev_code(contact: str) -> str:
    """Get stored verification code in dev mode"""
    return _dev_codes.get(contact, "")
