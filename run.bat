@echo off
cd /d "c:\Users\SOOQ ELASER\OneDrive\Desktop\smart_budget_tracker"
cls
echo ============================================================
echo Smart Budget Tracker - Starting...
echo ============================================================
echo.
echo The app will be available at: http://localhost:8000
echo.
echo Press CTRL+C to stop the server
echo.
echo Useful links:
echo - Signup: http://localhost:8000/signup
echo - Login:  http://localhost:8000/login
echo - Health: http://localhost:8000/health
echo - Docs:   http://localhost:8000/docs
echo.
echo ============================================================
echo.
echo Starting server...
echo.
uvicorn main:app --reload --host 0.0.0.0 --port 8000
pause

