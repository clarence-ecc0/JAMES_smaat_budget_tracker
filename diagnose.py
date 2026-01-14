#!/usr/bin/env python3
"""Diagnostic script to find startup issues"""

import sys
import os

print("=" * 70)
print("SMART BUDGET TRACKER - DIAGNOSTIC CHECK")
print("=" * 70)

# Step 1: Check Python version
print("\n[1/6] Python Version Check")
print(f"Version: {sys.version}")
print(f"Executable: {sys.executable}")

# Step 2: Check working directory
print("\n[2/6] Working Directory Check")
cwd = os.getcwd()
print(f"Current: {cwd}")
required_files = ['main.py', 'database.py', 'templates', 'static', 'requirements.txt']
for f in required_files:
    exists = os.path.exists(f)
    status = "✓" if exists else "✗"
    print(f"  {status} {f}")

# Step 3: Check imports
print("\n[3/6] Checking Required Imports")
packages = {
    'fastapi': 'FastAPI',
    'uvicorn': 'Uvicorn',
    'jinja2': 'Jinja2',
    'cryptography': 'Cryptography',
    'twilio': 'Twilio',
}

for pkg, name in packages.items():
    try:
        __import__(pkg)
        print(f"  ✓ {name}")
    except ImportError as e:
        print(f"  ✗ {name} - {str(e)}")

# Step 4: Try to import database
print("\n[4/6] Testing Database Module")
try:
    from database import create_tables, get_connection
    print("  ✓ Database imports successful")
    
    print("  Testing database connection...")
    conn = get_connection()
    print("  ✓ Database connection OK")
    
    print("  Creating tables...")
    create_tables()
    print("  ✓ Tables created")
    
    conn.close()
except Exception as e:
    print(f"  ✗ Database error: {str(e)}")
    import traceback
    traceback.print_exc()

# Step 5: Try to import main app
print("\n[5/6] Testing Main App Import")
try:
    from main import app
    print("  ✓ Main app imports successful")
    
    routes = [route.path for route in app.routes]
    print(f"  ✓ App has {len(routes)} routes")
    
    # Check for critical routes
    critical_routes = ['/signup', '/login', '/health']
    for route in critical_routes:
        if route in routes:
            print(f"    ✓ {route}")
        else:
            print(f"    ✗ {route} MISSING!")
            
except Exception as e:
    print(f"  ✗ Main app error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 6: Try to start the app
print("\n[6/6] Testing App Startup")
try:
    print("  Attempting to create a test request...")
    from fastapi.testclient import TestClient
    client = TestClient(app)
    
    response = client.get("/health")
    print(f"  ✓ Health check response: {response.status_code}")
    print(f"    Data: {response.json()}")
    
except Exception as e:
    print(f"  ✗ Startup test error: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("DIAGNOSTIC COMPLETE")
print("=" * 70)
print("\nTo start the app, run:")
print("  python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000")
print("\nOr use the batch file:")
print("  run.bat")
