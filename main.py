from fastapi import FastAPI, Request, Form, HTTPException, Cookie, Query
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from datetime import datetime, timedelta
import sqlite3
import json
import secrets
from database import (
    get_connection, create_tables, verify_pin,
    get_user_by_name, get_user_by_id,
    create_user_simple
)
from services.forecasting import (
    forecast_30_days, forecast_90_days, forecast_by_category, get_spending_velocity
)
from services.ai_advisor import (
    schedule_aware_recommendations, get_schedule_upcoming,
    get_category_budget_utilization, dismiss_recommendation
)

app = FastAPI(title="smaat tracker")

# Session management
SESSIONS = {}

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
    # Session expires after 7 days
    if datetime.now() - session["created_at"] > timedelta(days=7):
        SESSIONS.pop(session_token, None)
        return None
    return session["user_id"]

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Initialize database
print("Initializing database...")
create_tables()
print("✓ Database initialized")


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "message": "Smart Budget Tracker is running"}


# Authentication Routes
@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})


@app.post("/signup/create")
async def signup_create(
    name: str = Form(...),
    pin: str = Form(...)
):
    result = create_user_simple(name, pin)
    return JSONResponse(content=result)


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/login/verify")
async def login_verify(
    name: str = Form(...),
    pin: str = Form(...)
):
    user = get_user_by_name(name)
    if not user:
        return JSONResponse(content={"success": False, "error": "User not found"})
    
    if verify_pin(user["id"], pin):
        session_token = create_session(user["id"])
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(key="session_token", value=session_token, httponly=True)
        return response
    
    return JSONResponse(content={"success": False, "error": "Invalid PIN"})


@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(key="session_token")
    return response


# Helper function to get database data
def get_dashboard_data(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get total income
    cursor.execute("SELECT IFNULL(SUM(amount), 0) FROM income WHERE user_id = ?", (user_id,))
    total_income = cursor.fetchone()[0]
    
    # Get total expenses
    cursor.execute("SELECT IFNULL(SUM(amount), 0) FROM expenses WHERE user_id = ?", (user_id,))
    total_expenses = cursor.fetchone()[0]
    
    # Get expenses by category
    cursor.execute("""
        SELECT category, SUM(amount) as total
        FROM expenses
        WHERE user_id = ?
        GROUP BY category
        ORDER BY total DESC
    """, (user_id,))
    category_data = cursor.fetchall()
    
    # Get recent transactions
    cursor.execute("""
        SELECT 'Expense' as type, description, category, date, amount FROM expenses WHERE user_id = ?
        UNION ALL
        SELECT 'Income' as type, source as description, 'Income' as category, date, amount FROM income WHERE user_id = ?
        ORDER BY date DESC
        LIMIT 10
    """, (user_id, user_id))
    recent_transactions = cursor.fetchall()
    
    # Get daily spending
    cursor.execute("""
        SELECT date, SUM(amount) as total
        FROM expenses
        WHERE user_id = ?
        GROUP BY date
        ORDER BY date DESC
        LIMIT 30
    """, (user_id,))
    daily_spending = cursor.fetchall()
    
    conn.close()
    
    return {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': total_income - total_expenses,
        'savings_rate': (total_income - total_expenses) / total_income * 100 if total_income > 0 else 0,
        'category_data': category_data,
        'recent_transactions': recent_transactions,
        'daily_spending': daily_spending
    }


# Routes
@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, session_token: str = Cookie(None)):
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    data = get_dashboard_data(user_id)
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "page": "dashboard",
        **data
    })



@app.get("/transactions", response_class=HTMLResponse)
async def transactions(request: Request, session_token: str = Cookie(None)):
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT 'Expense' as type, id, description, category, date, amount FROM expenses WHERE user_id = ?
        UNION ALL
        SELECT 'Income' as type, id, source as description, 'Income' as category, date, amount FROM income WHERE user_id = ?
        ORDER BY date DESC
    """, (user_id, user_id))
    all_transactions = cursor.fetchall()
    
    cursor.execute("SELECT DISTINCT name FROM categories WHERE user_id = ? ORDER BY name", (user_id,))
    categories = [row[0] for row in cursor.fetchall()]
    
    conn.close()
    
    return templates.TemplateResponse("transactions.html", {
        "request": request,
        "page": "transactions",
        "transactions": all_transactions,
        "categories": categories
    })


@app.post("/transactions/add")
async def add_transaction(
    description: str = Form(...),
    amount: float = Form(...),
    trans_type: str = Form(...),
    category: str = Form(...),
    date: str = Form(...),
    session_token: str = Cookie(None)
):
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_connection()
    cursor = conn.cursor()
    
    if trans_type == "Expense":
        cursor.execute(
            "INSERT INTO expenses (user_id, amount, category, description, date) VALUES (?, ?, ?, ?, ?)",
            (user_id, amount, category, description, date)
        )
    else:
        cursor.execute(
            "INSERT INTO income (user_id, amount, source, date) VALUES (?, ?, ?, ?)",
            (user_id, amount, description, date)
        )
    
    conn.commit()
    conn.close()
    
    return RedirectResponse(url="/transactions", status_code=303)


@app.post("/transactions/delete")
async def delete_transaction(
    request: Request,
    session_token: str = Cookie(None)
):
    user_id = get_session_user(session_token)
    if not user_id:
        return JSONResponse(content={"error": "Unauthorized"}, status_code=401)

    body = await request.json()
    trans_type = body.get("type")
    trans_id = body.get("id")
    if not trans_type or not trans_id:
        return JSONResponse(content={"error": "Missing id or type"}, status_code=400)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        if trans_type == "Expense":
            cursor.execute("DELETE FROM expenses WHERE id = ? AND user_id = ?", (trans_id, user_id))
        else:
            cursor.execute("DELETE FROM income WHERE id = ? AND user_id = ?", (trans_id, user_id))

        conn.commit()
        return JSONResponse(content={"success": True, "deleted": cursor.rowcount})
    except Exception as e:
        print(f"Error deleting transaction: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse(content={"error": str(e)}, status_code=500)
    finally:
        conn.close()


@app.post("/transactions/edit")
async def edit_transaction(
    trans_id: int = Form(None),
    original_type: str = Form(None),
    description: str = Form(None),
    amount: float = Form(None),
    trans_type: str = Form(None),
    category: str = Form(""),
    date: str = Form(None),
    session_token: str = Cookie(None)
):
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    # Debug logging
    print(f"Edit transaction called: ID={trans_id}, Type={trans_type}, Original={original_type}")
    print(f"Description={description}, Amount={amount}, Category={category}, Date={date}")
    
    if not trans_id or not original_type or not description or not amount or not trans_type or not date:
        print("Missing required fields!")
        return JSONResponse(content={"error": "Missing required fields"}, status_code=400)
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # If type changed, delete from old table and insert into new
    if original_type != trans_type:
        if original_type == "Expense":
            cursor.execute("DELETE FROM expenses WHERE id = ? AND user_id = ?", (trans_id, user_id))
        else:
            cursor.execute("DELETE FROM income WHERE id = ? AND user_id = ?", (trans_id, user_id))
        
        if trans_type == "Expense":
            cursor.execute(
                "INSERT INTO expenses (user_id, amount, category, description, date) VALUES (?, ?, ?, ?, ?)",
                (user_id, amount, category, description, date)
            )
        else:
            cursor.execute(
                "INSERT INTO income (user_id, amount, source, date) VALUES (?, ?, ?, ?)",
                (user_id, amount, description, date)
            )
    else:
        # Update in the same table
        if trans_type == "Expense":
            cursor.execute(
                "UPDATE expenses SET amount = ?, category = ?, description = ?, date = ? WHERE id = ? AND user_id = ?",
                (amount, category, description, date, trans_id, user_id)
            )
        else:
            cursor.execute(
                "UPDATE income SET amount = ?, source = ?, date = ? WHERE id = ? AND user_id = ?",
                (amount, description, date, trans_id, user_id)
            )
    
    conn.commit()
    conn.close()
    
    return RedirectResponse(url="/transactions", status_code=303)


@app.get("/categories", response_class=HTMLResponse)
async def categories(request: Request, session_token: str = Cookie(None)):
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_connection()
    cursor = conn.cursor()
    
    current_month = datetime.now().strftime("%Y-%m")
    
    cursor.execute("""
        SELECT 
            c.id, c.name, c.monthly_limit,
            IFNULL(SUM(CASE WHEN strftime('%Y-%m', e.date) = ? THEN e.amount ELSE 0 END), 0) as current_spent
        FROM categories c
        LEFT JOIN expenses e ON c.name = e.category AND e.user_id = ?
        WHERE c.user_id = ?
        GROUP BY c.id, c.name, c.monthly_limit
        ORDER BY c.name
    """, (current_month, user_id, user_id))
    category_list = cursor.fetchall()
    
    conn.close()
    
    return templates.TemplateResponse("categories.html", {
        "request": request,
        "page": "categories",
        "categories": category_list,
        "current_month": datetime.now().strftime("%B %Y")
    })


@app.post("/categories/add")
async def add_category(
    name: str = Form(...),
    monthly_limit: float = Form(...),
    session_token: str = Cookie(None)
):
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO categories (user_id, name, monthly_limit)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id, name) DO UPDATE SET
        monthly_limit = excluded.monthly_limit
    """, (user_id, name, monthly_limit))
    
    conn.commit()
    conn.close()
    
    return RedirectResponse(url="/categories", status_code=303)




# Forecasting Routes
@app.get("/forecasts", response_class=HTMLResponse)
async def forecasts_page(request: Request, session_token: str = Cookie(None)):
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    forecast_30 = forecast_30_days(user_id)
    forecast_90 = forecast_90_days(user_id)
    by_category = forecast_by_category(user_id, days=30)
    velocity = get_spending_velocity(user_id, 30)
    
    return templates.TemplateResponse("forecasts.html", {
        "request": request,
        "page": "forecasts",
        "forecast_30": forecast_30,
        "forecast_90": forecast_90,
        "by_category": by_category,
        "velocity": velocity
    })





# AI Advisor Route
@app.get("/advisor", response_class=HTMLResponse)
async def ai_advisor(request: Request, session_token: str = Cookie(None)):
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    
    recommendations = schedule_aware_recommendations(user_id)
    budget_util = get_category_budget_utilization(user_id)
    forecast_30 = forecast_30_days(user_id)
    
    return templates.TemplateResponse("advisor.html", {
        "request": request,
        "page": "advisor",
        "recommendations": recommendations,
        "budget_utilization": budget_util,
        "forecast_30": forecast_30
    })


@app.post("/advisor/dismiss/{rec_id}")
async def dismiss_rec(rec_id: int):
    dismiss_recommendation(rec_id)
    return RedirectResponse(url="/advisor", status_code=303)


@app.get("/settings", response_class=HTMLResponse)
async def settings(request: Request, session_token: str = Cookie(None)):
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "page": "settings"
    })


@app.post("/settings/reset")
async def reset_data(session_token: str = Cookie(None)):
    user_id = get_session_user(session_token)
    if not user_id:
        return RedirectResponse(url="/login", status_code=303)
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM expenses WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM income WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM schedule WHERE user_id = ?", (user_id,))
    
    conn.commit()
    conn.close()
    
    return RedirectResponse(url="/settings", status_code=303)


@app.get("/insights", response_class=HTMLResponse)
async def insights(request: Request):
    """Legacy insights endpoint - redirects to advisor"""
    return RedirectResponse(url="/advisor", status_code=303)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
