#!/usr/bin/env python3
"""Test if the app can start without errors"""

import sys
import traceback

print("=" * 60)
print("Smart Budget Tracker - Startup Test")
print("=" * 60)

try:
    print("\n1. Testing imports...")
    from database import create_tables, get_connection
    print("   ✓ Database imports OK")
    
    from main import app
    print("   ✓ FastAPI app imports OK")
    
    print("\n2. Initializing database...")
    create_tables()
    print("   ✓ Database tables created")
    
    print("\n3. Testing database connection...")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    conn.close()
    print(f"   ✓ Database has {len(tables)} tables")
    for table in tables:
        print(f"     - {table[0]}")
    
    print("\n4. Checking endpoints...")
    routes = [route.path for route in app.routes]
    print(f"   ✓ App has {len(routes)} routes:")
    for route in sorted(routes):
        print(f"     - {route}")
    
    print("\n" + "=" * 60)
    print("✓ All checks passed! App should start correctly.")
    print("=" * 60)
    print("\nTo start the app, run:")
    print("  uvicorn main:app --reload")
    print("\nThen visit: http://localhost:8000")
    
except Exception as e:
    print(f"\n✗ ERROR: {str(e)}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)
