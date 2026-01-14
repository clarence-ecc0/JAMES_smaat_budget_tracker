@echo off
cd /d "c:\Users\SOOQ ELASER\OneDrive\Desktop\smart_budget_tracker"
cls
echo.
echo ============================================================
echo Smart Budget Tracker - SIMPLE TEST SERVER
echo ============================================================
echo.
echo This is a simplified version that bypasses service imports
echo to help diagnose the startup issue.
echo.
echo Server will be available at: http://localhost:8000
echo.
echo Press CTRL+C to stop
echo.
echo ============================================================
echo.
python simple_app.py
pause
