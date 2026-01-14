@echo off
REM Smart Budget Tracker - QUICK START GUIDE
REM This script will help you get the server running

cd /d "c:\Users\SOOQ ELASER\OneDrive\Desktop\smart_budget_tracker"
cls

echo.
echo ========================================
echo SMART BUDGET TRACKER
echo Quick Start Guide
echo ========================================
echo.

echo [STEP 1] Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed!
    echo Visit: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo.
echo [STEP 2] Checking dependencies...
python check_env.py
echo.

echo [STEP 3] Running diagnostic...
python diagnose.py
echo.

echo ========================================
echo Ready to start the server!
echo ========================================
echo.
echo Choose how to start:
echo.
echo Option A: Run SIMPLE version (recommended first)
echo   Command: python simple_app.py
echo.
echo Option B: Run FULL version
echo   Command: python -m uvicorn main:app --reload
echo.
echo Option C: Double-click run.bat
echo.
echo Once running, visit: http://localhost:8000
echo.

pause
