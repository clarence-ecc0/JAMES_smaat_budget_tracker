# Email and SMS Verification Setup Guide

## Overview
The smaat tracker now sends **real verification codes** via Email and SMS to ensure users are providing valid contact information.

## 🔧 Configuration

### Development Mode (Default)
By default, the app runs in **DEV_MODE** which means:
- ✅ No external services required
- ✅ Verification codes printed to console
- ✅ Perfect for testing
- ❌ Codes not sent to actual email/phone

To use dev mode, set environment variable:
```bash
DEV_MODE=true
```

### Production Mode (Real Email/SMS)
For production, you need to configure email and SMS services.

---

## 📧 Email Configuration (Gmail SMTP)

### Step 1: Create App Password in Gmail
1. Go to your Google Account: https://myaccount.google.com/
2. Navigate to **Security** → **2-Step Verification** (enable if not already)
3. Scroll down to **App passwords**
4. Generate a new app password for "Mail"
5. Copy the 16-character password

### Step 2: Set Environment Variables
```bash
# Email Settings
EMAIL_USER=your.email@gmail.com
EMAIL_PASSWORD=your-16-char-app-password
EMAIL_FROM="smaat tracker <noreply@yourdomain.com>"
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587

# Disable dev mode to enable real sending
DEV_MODE=false
```

### Alternative Email Providers

#### **SendGrid** (Recommended for production)
```bash
pip install sendgrid
```
Update `services/notifications.py` to use SendGrid API

#### **Mailgun**
```bash
pip install mailgun
```
Similar integration to SendGrid

#### **Microsoft Outlook/Office365**
```bash
EMAIL_HOST=smtp-mail.outlook.com
EMAIL_PORT=587
```

---

## 📱 SMS Configuration (Twilio)

### Step 1: Create Twilio Account
1. Sign up at https://www.twilio.com/try-twilio
2. Verify your email and phone
3. Get **$15.50 free credit** (trial)

### Step 2: Get Credentials
1. Go to **Console Dashboard**
2. Copy your **Account SID**
3. Copy your **Auth Token**
4. Get a **Twilio Phone Number** (free with trial)

### Step 3: Set Environment Variables
```bash
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Disable dev mode
DEV_MODE=false
```

### Step 4: Install Twilio
```bash
pip install twilio
```

### Trial Limitations
- Only verified phone numbers can receive SMS
- Add test numbers in Twilio Console → **Phone Numbers** → **Verified Caller IDs**

### Alternative SMS Providers

#### **Africa's Talking** (Best for Nigeria/Africa)
- Website: https://africastalking.com/
- More reliable for African phone numbers
- Lower costs for SMS in Africa

```python
# Install
pip install africastalking

# Usage (update notifications.py)
import africastalking
africastalking.initialize(username, api_key)
sms = africastalking.SMS
response = sms.send(message, [phone])
```

#### **Termii** (Nigeria-specific)
- Website: https://termii.com/
- Excellent for Nigerian numbers
- Direct carrier integration

---

## 🔐 Setting Environment Variables

### Windows (PowerShell)
```powershell
# Temporary (current session only)
$env:EMAIL_USER="your.email@gmail.com"
$env:EMAIL_PASSWORD="your-app-password"
$env:TWILIO_ACCOUNT_SID="your_sid"
$env:TWILIO_AUTH_TOKEN="your_token"
$env:TWILIO_PHONE_NUMBER="+1234567890"
$env:DEV_MODE="false"

# Permanent
[System.Environment]::SetEnvironmentVariable('EMAIL_USER', 'your.email@gmail.com', 'User')
```

### macOS/Linux (Bash)
```bash
# Temporary
export EMAIL_USER="your.email@gmail.com"
export EMAIL_PASSWORD="your-app-password"
export TWILIO_ACCOUNT_SID="your_sid"
export TWILIO_AUTH_TOKEN="your_token"
export TWILIO_PHONE_NUMBER="+1234567890"
export DEV_MODE="false"

# Permanent (add to ~/.bashrc or ~/.zshrc)
echo 'export EMAIL_USER="your.email@gmail.com"' >> ~/.bashrc
```

### Using .env File (Recommended)
Create a `.env` file in project root:
```bash
# .env
EMAIL_USER=your.email@gmail.com
EMAIL_PASSWORD=your-app-password
EMAIL_FROM=smaat tracker <noreply@smaattracker.com>
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587

TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890

DEV_MODE=false
```

Then install and use python-dotenv:
```bash
pip install python-dotenv
```

Update `main.py`:
```python
from dotenv import load_dotenv
load_dotenv()  # Add this at the top
```

---

## 🧪 Testing the Integration

### Test Email Sending
```python
from services.notifications import send_email_verification

result = send_email_verification("your.email@gmail.com", "123456")
print(result)
# Should return: {"success": True, "message": "Verification code sent..."}
```

### Test SMS Sending
```python
from services.notifications import send_sms_verification

result = send_sms_verification("+1234567890", "123456")
print(result)
# Should return: {"success": True, "message": "Verification code sent..."}
```

### Test Full Signup Flow
1. Start app: `python main.py`
2. Navigate to http://localhost:8000/signup
3. Enter email or phone
4. Check email inbox or phone messages for code
5. Enter received code and create PIN
6. Verify successful login

---

## 📊 Verification Code Details

### Code Generation
- **Format**: 6-digit numeric code
- **Generation**: Cryptographically secure random (`secrets` module)
- **Expiry**: 10 minutes from generation
- **Storage**: Stored in database with expiry timestamp

### Code Validation
- ✅ Exact match required
- ✅ Expiry checked before validation
- ✅ One-time use (marked as verified after use)
- ✅ Cannot reuse expired codes

### Security Features
- Codes never logged in production
- Encrypted transmission (HTTPS)
- Rate limiting (TODO: Add rate limiting middleware)
- Expiry enforcement

---

## 🚨 Troubleshooting

### Email Not Sending
**Error**: `Authentication failed` or `Username and Password not accepted`
- ✅ Check you're using **App Password**, not regular password
- ✅ Enable 2-Factor Authentication in Google
- ✅ Check EMAIL_USER and EMAIL_PASSWORD are set correctly

**Error**: `SMTPServerDisconnected`
- ✅ Check EMAIL_HOST and EMAIL_PORT are correct
- ✅ Firewall may be blocking port 587
- ✅ Try port 465 with SSL instead of TLS

### SMS Not Sending
**Error**: `Unable to create record: Authenticate`
- ✅ Check TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN
- ✅ Verify credentials in Twilio Console

**Error**: `Phone number is not verified`
- ✅ Using trial account - add number to Verified Caller IDs
- ✅ Upgrade to paid account for unrestricted sending

**Error**: `Invalid phone number format`
- ✅ Use E.164 format: +[country code][number]
- ✅ Example Nigeria: +2348012345678
- ✅ Example US: +14155552671

### General Issues
**Verification code expired**
- User has 10 minutes to enter code
- Restart signup process to get new code

**Code not received**
- Check spam/junk folder for emails
- Verify phone number format for SMS
- Check Twilio logs in Console Dashboard
- Ensure DEV_MODE=false for production

---

## 💰 Cost Estimates

### Email (Gmail SMTP)
- **Free**: Unlimited emails with Gmail account
- **Limitation**: 500 emails per day
- **Recommendation**: Use SendGrid for high volume

### SMS (Twilio)
- **Trial**: $15.50 free credit
- **US/Canada**: $0.0079 per SMS
- **Nigeria**: $0.035 - $0.10 per SMS
- **Recommendation**: Use Africa's Talking for African markets

### Alternatives for Cost Savings
- **SendGrid**: 100 free emails/day forever
- **Africa's Talking**: Better rates for Africa
- **Termii**: Competitive Nigerian SMS rates

---

## 🔒 Security Best Practices

1. **Never commit credentials to Git**
   ```bash
   # Add to .gitignore
   .env
   *.env
   ```

2. **Use environment variables in production**

3. **Rotate API keys regularly**

4. **Monitor usage** to detect abuse

5. **Implement rate limiting** (upcoming feature)

6. **Use HTTPS** in production

7. **Validate phone/email format** before sending

---

## 🎯 Next Steps

1. Set up email configuration (Gmail recommended for testing)
2. Set up SMS configuration (Twilio trial for testing)
3. Test signup flow with real email/phone
4. Move to production providers for scaling
5. Implement rate limiting middleware
6. Add resend code functionality
7. Add email templates customization

For questions or issues, check the main README.md or open an issue on GitHub.
