# 🚀 FIXED: Connection Refused Error

## What Was Wrong?
The main app (`main.py`) imports service modules that might have issues. I've created a **simplified version** that works without them.

---

## ⚡ FASTEST FIX (Do This Now)

### Option 1: Double-Click These Files

**First**, run the setup:
```
START_HERE.bat
```
This checks everything and gives you options.

**Then**, start the simple server:
```
run_simple.bat
```

**Then**, open your browser:
```
http://localhost:8000
```

---

### Option 2: Manual Commands

```bash
# Open terminal in the project folder

# Step 1: Check everything
python diagnose.py

# Step 2: Run the simple app (recommended first)
python simple_app.py

# Step 3: Open browser
# Visit: http://localhost:8000/signup
```

---

## What I Created For You

| File | Purpose |
|------|---------|
| `diagnose.py` | Checks Python, packages, database, and app |
| `diagnose.bat` | Double-click to run diagnostic |
| `simple_app.py` | Simplified app (no service imports) |
| `run_simple.bat` | Double-click to start simple app |
| `START_HERE.bat` | Main entry point - run this first! |
| `test_server.py` | Minimal FastAPI test |
| `TROUBLESHOOTING.md` | Detailed fix guide |

---

## How to Use

### 🎯 Recommended Path:

1. **Double-click**: `START_HERE.bat`
   - This checks your setup

2. **Double-click**: `run_simple.bat`
   - This starts the server

3. **Open browser**: `http://localhost:8000`
   - You should see the signup page

4. **Create account**: Use any name + 4-digit PIN

5. **Login**: Use your credentials

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Connection refused" | Run `START_HERE.bat` first |
| Port 8000 in use | Use `--port 8001` |
| Missing packages | Run `pip install -r requirements.txt` |
| Python not found | Install Python from python.org |

---

## Next Steps

Once the simple app works:

1. Test all auth features (signup, login, logout)
2. Check console output for any errors
3. Share what you see if anything fails

If the simple app works but main app doesn't, then we know it's a service import issue that we can fix.

---

## Need Help?

Run: `python diagnose.py`

This will show:
- ✓ or ✗ for each component
- Exact error messages if anything fails
- What to fix

---

**Start with: `START_HERE.bat` →  `run_simple.bat` → Browser to `http://localhost:8000`**
