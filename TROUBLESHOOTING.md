# Troubleshooting: Connection Refused Error

## Quick Fix (Try These in Order)

### 1. Run Diagnostic (FASTEST)
```bash
python diagnose.py
```
This will check everything and show exact errors if any.

Or double-click: `diagnose.bat`

---

### 2. Run Simple Test Server
If diagnostic passes but main app doesn't work:
```bash
python simple_app.py
```

Or double-click: `run_simple.bat`

This uses only the auth system without service imports.

---

### 3. Try Test FastAPI Server
To verify FastAPI itself is working:
```bash
python test_server.py
```

This is the absolute minimum test.

---

## Common Issues & Fixes

### Issue: `ERR_CONNECTION_REFUSED`

**Cause 1: App isn't running**
- ✓ Check if terminal window is showing the server
- ✓ Look for: "Uvicorn running on http://0.0.0.0:8000"
- **Fix**: Run the server command in a terminal

**Cause 2: Port 8000 is already in use**
- ✓ Check if another app is using port 8000
- **Fix**: Use a different port:
  ```bash
  uvicorn main:app --port 8001
  ```
  Then visit: http://localhost:8001

**Cause 3: Python import errors**
- ✓ Run `python diagnose.py` to check for errors
- ✓ Look at terminal output for error messages
- **Fix**: Install missing packages:
  ```bash
  pip install -r requirements.txt
  ```

**Cause 4: Firewall blocking connection**
- ✓ Check Windows Firewall settings
- **Fix**: Allow Python through firewall, or use:
  ```bash
  uvicorn main:app --host 127.0.0.1
  ```
  Then visit: http://127.0.0.1:8000

---

## Step-by-Step Verification

### Step 1: Check Python
```bash
python --version
```
Should show Python 3.8 or higher

### Step 2: Check Dependencies
```bash
python check_env.py
```
All should show ✓

### Step 3: Run Diagnostic
```bash
python diagnose.py
```
All should show ✓

### Step 4: Start Simple Server
```bash
python simple_app.py
```
Should show "Uvicorn running on http://0.0.0.0:8000"

### Step 5: Test in Browser
Visit: http://localhost:8000/health

Should show: `{"status":"ok","message":"..."}`

### Step 6: Test Signup
Visit: http://localhost:8000/signup

Should show signup form

---

## Terminal Output Examples

### ✓ CORRECT - Server is running
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete
```

### ✗ WRONG - Import error
```
ModuleNotFoundError: No module named 'fastapi'
```
**Fix**: `pip install -r requirements.txt`

### ✗ WRONG - Port in use
```
Address already in use
```
**Fix**: Use different port with `--port 8001`

### ✗ WRONG - Database error
```
Error creating tables
```
**Fix**: Run `python diagnose.py` to see exact error

---

## If Everything Else Fails

### Option 1: Clean Start
```bash
# Delete the database
del data\budget.db

# Reinstall packages
pip install -r requirements.txt --force-reinstall

# Run simple app
python simple_app.py
```

### Option 2: Check file structure
Make sure you have these files:
```
smart_budget_tracker/
├── main.py ✓
├── database.py ✓
├── templates/
│   ├── signup.html ✓
│   └── login.html ✓
├── static/ ✓
├── services/ ✓
└── requirements.txt ✓
```

### Option 3: Try different port
```bash
python -m uvicorn simple_app:app --port 8001
```
Then visit: http://localhost:8001

---

## Getting Help

If none of these work, provide this information:

1. Output of: `python diagnose.py`
2. Output of: `python simple_app.py` (first 50 lines)
3. Windows/Mac/Linux OS
4. Python version: `python --version`
5. Any error messages from terminal

---

## Summary

**The fastest path forward:**

1. Open terminal in project folder
2. Run: `python diagnose.py`
3. If any ✗ appears, fix it according to the error
4. Then run: `python simple_app.py`
5. Visit: http://localhost:8000/health
6. If that works, main app should also work
