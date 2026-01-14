# Smart Budget Tracker - Startup Guide

## Quick Start

### Step 1: Check Your Environment
```bash
python check_env.py
```
This will verify all dependencies are installed.

### Step 2: Test the Application
```bash
python test_startup.py
```
This will verify the app can start without errors.

### Step 3: Start the Server
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

You should see output like:
```
Initializing database...
✓ Database initialized
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### Step 4: Access the App
Open your browser and go to:
- **Main App**: http://localhost:8000
- **Health Check**: http://localhost:8000/health
- **API Docs**: http://localhost:8000/docs

---

## Troubleshooting

### "localhost refused to connect"
- Make sure the app is actually running
- Check that port 8000 is not in use by another application
- Try a different port: `uvicorn main:app --port 8001`

### "signup failed status 405"
- This means the server is running but the endpoint isn't accepting POST
- Check the console output for error messages
- Verify all files have been saved correctly
- Try refreshing the page (Ctrl+F5)

### "Connection refused"
- The app is not running
- Make sure you ran the uvicorn command successfully
- Check for any error messages in the terminal

### Missing packages
- Run: `pip install -r requirements.txt`
- Verify with: `python check_env.py`

---

## Testing the Auth System

### Create an Account
1. Go to http://localhost:8000/signup
2. Enter a name (e.g., "John")
3. Enter a 4-digit PIN (e.g., "1234")
4. Confirm the PIN
5. Click "Create Account"

### Login
1. Go to http://localhost:8000/login
2. Enter your name
3. Enter your 4-digit PIN
4. Click "Sign In"

---

## Advanced: Port Forwarding (if needed)

If you want to access from another machine:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Then access from other machines at: `http://<your-ip>:8000`

---

## Debug Mode

To see detailed logs, run with:
```bash
uvicorn main:app --reload --log-level debug
```

---

Need help? Check the console output for detailed error messages!
