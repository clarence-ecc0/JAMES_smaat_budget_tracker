#!/usr/bin/env python3
"""Minimal test server to verify FastAPI works"""

print("Starting minimal test server...")
print("=" * 60)

from fastapi import FastAPI

test_app = FastAPI(title="Test App")

@test_app.get("/")
async def root():
    return {"message": "Test server is working!"}

@test_app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    print("\n✓ FastAPI and Uvicorn imports successful")
    print("✓ Starting test server on http://localhost:8000")
    print("\nPress CTRL+C to stop")
    print("=" * 60 + "\n")
    
    try:
        uvicorn.run(test_app, host="0.0.0.0", port=8000)
    except Exception as e:
        print(f"\n✗ Error starting server: {str(e)}")
        import traceback
        traceback.print_exc()
