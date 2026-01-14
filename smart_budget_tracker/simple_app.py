#!/usr/bin/env python3
"""
Simple standalone test of just the auth system
This bypasses all service imports to test if that's the issue
"""

from fastapi import FastAPI, Request, Form, HTTPException, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from datetime import datetime, timedelta
import secrets
import os

# Import only database functions
from database import (
    get_connection, create_tables, verify_pin,
    get_user_by_name, get_user_by_id,
    create_user_simple
)

print("=" * 70)
print("SIMPLE AUTH TEST SERVER")
print("=" * 70)

app = FastAPI(title="smaat tracker - Auth Test")

# Session management
SESSIONS = {}
PIN_ATTEMPTS = {}
MAX_PIN_ATTEMPTS = 5
LOCK_MINUTES = 15

def create_session(user_id: int) -> str:
    """Create a new session token"""
    token = secrets.token_urlsafe(32)
    SESSIONS[token] = {
        "user_id": user_id,
        "created_at": datetime.now()
    }
    return token

def get_session_user(session_token: str = None) -> int:
    """Get user ID from session token"""
    if not session_token or session_token not in SESSIONS:
        return None
    session = SESSIONS[session_token]
    if datetime.now() - session["created_at"] > timedelta(hours=24):
        del SESSIONS[session_token]
        return None
    return session["user_id"]

# Mount static files
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Initialize database
print("\n[1] Initializing database...")
create_tables()
print("    ✓ Database initialized")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "message": "Simple Auth Test Server is running"}

# Authentication Routes
@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@app.post("/signup/verify")
async def signup_verify(
    name: str = Form(...),
    pin: str = Form(...)
):
    """Create a new user with name and PIN"""
    print(f"\n[SIGNUP] name='{name}', pin='{pin}'")
    try:
        result = create_user_simple(name, pin)
        print(f"[SIGNUP] Result: {result}")
        
        if result.get("success"):
            user_id = result.get("user_id")
            session_token = create_session(user_id)
            response = RedirectResponse(url="/", status_code=303)
            response.set_cookie(key="session_token", value=session_token, httponly=True)
            return response
        
        return {"success": False, "error": result.get("error", "Signup failed")}
    except Exception as e:
        print(f"[SIGNUP ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        return {"success": False, "error": f"Server error: {str(e)}"}

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login/verify")
async def login_verify(
    name: str = Form(...),
    pin: str = Form(...)
):
    """Verify user login with name and PIN"""
    print(f"\n[LOGIN] name='{name}', pin='{pin}'")
    
    user = get_user_by_name(name)
    if not user:
        return {"success": False, "error": "User not found"}
    
    user_id = user["id"]
    entry = PIN_ATTEMPTS.get(user_id, {"count": 0, "locked_until": None})
    if entry.get("locked_until") and datetime.now() < entry["locked_until"]:
        return {"success": False, "error": "Too many failed attempts. Please try again later."}
    
    if verify_pin(user_id, pin):
        PIN_ATTEMPTS.pop(user_id, None)
        session_token = create_session(user_id)
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(key="session_token", value=session_token, httponly=True)
        return response
    
    entry["count"] = entry.get("count", 0) + 1
    if entry["count"] >= MAX_PIN_ATTEMPTS:
        entry["locked_until"] = datetime.now() + timedelta(minutes=LOCK_MINUTES)
        PIN_ATTEMPTS[user_id] = entry
        return {"success": False, "error": "Too many failed attempts. Please try again later."}
    else:
        PIN_ATTEMPTS[user_id] = entry
        remaining = MAX_PIN_ATTEMPTS - entry["count"]
        return {"success": False, "error": f"Wrong PIN. {remaining} attempts left."}

@app.get("/logout")
async def logout():
    """Logout user"""
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(key="session_token")
    return response

@app.get("/", response_class=HTMLResponse)
async def index(request: Request, session_token: str = Cookie(None)):
    """Simple dashboard placeholder"""
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    user = get_user_by_id(user_id)
    return f"""
    <html>
        <head>
            <title>Dashboard - Smart Budget Tracker</title>
            <style>
                body {{ font-family: Arial; margin: 40px; }}
                .container {{ max-width: 600px; margin: 0 auto; }}
                h1 {{ color: #9333ea; }}
                button {{ background: #10b981; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }}
                button:hover {{ background: #059669; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>✓ Logged In!</h1>
                <p>Welcome, <strong>{user['name']}</strong>!</p>
                <p>The authentication system is working correctly.</p>
                <p>Next step: Connect the full dashboard</p>
                <form action="/logout" method="get">
                    <button type="submit">Logout</button>
                </form>
            </div>
        </body>
    </html>
    """

if __name__ == "__main__":
    import uvicorn
    print("\n[2] Starting server...")
    print("    http://localhost:8000")
    print("    http://localhost:8000/health")
    print("    http://localhost:8000/signup")
    print("    http://localhost:8000/login")
    print("\n" + "=" * 70)
    print("Press CTRL+C to stop\n")
    
    try:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            reload=True,
            access_log=True
        )
    except KeyboardInterrupt:
        print("\n\n✓ Server stopped")
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
