"""
Forecasting service for budget predictions using statistical analysis
"""
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import statistics
from database import get_connection


def get_historical_spending(user_id: int, category: str = None, days: int = 90) -> List[Tuple]:
    """Get historical spending data for forecasting"""
    conn = get_connection()
    cursor = conn.cursor()
    
    date_limit = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    
    if category:
        cursor.execute("""
            SELECT date, amount, category
            FROM expenses
            WHERE user_id = ? AND category = ? AND date >= ?
            ORDER BY date
        """, (user_id, category, date_limit))
    else:
        cursor.execute("""
            SELECT date, amount, category
            FROM expenses
            WHERE user_id = ? AND date >= ?
            ORDER BY date
        """, (user_id, date_limit))
    
    data = cursor.fetchall()
    conn.close()
    return data


def calculate_daily_average(user_id: int, category: str = None) -> float:
    """Calculate average daily spending"""
    data = get_historical_spending(user_id, category, days=90)
    
    if not data:
        return 0
    
    # Group by date
    daily_totals = {}
    for date, amount, cat in data:
        if date not in daily_totals:
            daily_totals[date] = 0
        daily_totals[date] += amount
    
    if not daily_totals:
        return 0
    
    return statistics.mean(daily_totals.values())


def calculate_monthly_pattern(user_id: int, category: str = None) -> Dict:
    """Calculate spending patterns by month"""
    conn = get_connection()
    cursor = conn.cursor()
    
    if category:
        cursor.execute("""
            SELECT strftime('%Y-%m', date) as month, SUM(amount) as total
            FROM expenses
            WHERE user_id = ? AND category = ?
            GROUP BY month
            ORDER BY month DESC
            LIMIT 12
        """, (user_id, category))
    else:
        cursor.execute("""
            SELECT strftime('%Y-%m', date) as month, SUM(amount) as total
            FROM expenses
            WHERE user_id = ?
            GROUP BY month
            ORDER BY month DESC
            LIMIT 12
        """, (user_id,))
    
    months = cursor.fetchall()
    conn.close()
    
    if not months:
        return {"average": 0, "trend": "stable", "volatility": 0}
    
    amounts = [m[1] for m in months]
    avg = statistics.mean(amounts)
    
    # Calculate trend (is spending increasing or decreasing?)
    if len(amounts) > 1:
        recent_avg = statistics.mean(amounts[:len(amounts)//2])
        older_avg = statistics.mean(amounts[len(amounts)//2:])
        trend = "increasing" if recent_avg > older_avg else "decreasing"
    else:
        trend = "stable"
    
    # Calculate volatility
    volatility = statistics.stdev(amounts) if len(amounts) > 1 else 0
    
    return {
        "average": avg,
        "trend": trend,
        "volatility": volatility,
        "data": months
    }


def forecast_30_days(user_id: int, category: str = None) -> Dict:
    """Forecast spending for next 30 days"""
    daily_avg = calculate_daily_average(user_id, category)
    monthly_pattern = calculate_monthly_pattern(user_id, category)
    
    # Calculate 30-day forecast
    forecast_30 = daily_avg * 30
    
    # Adjust based on trend
    if monthly_pattern["trend"] == "increasing":
        forecast_30 *= 1.05  # 5% increase
    elif monthly_pattern["trend"] == "decreasing":
        forecast_30 *= 0.95  # 5% decrease
    
    return {
        "forecast_days": 30,
        "predicted_amount": round(forecast_30, 2),
        "daily_average": round(daily_avg, 2),
        "confidence_score": min(100, 100 - (monthly_pattern["volatility"] / 100)),
        "trend": monthly_pattern["trend"],
        "basis": "historical_average"
    }


def forecast_90_days(user_id: int, category: str = None) -> Dict:
    """Forecast spending for next 90 days"""
    daily_avg = calculate_daily_average(user_id, category)
    monthly_pattern = calculate_monthly_pattern(user_id, category)
    
    # Calculate 90-day forecast
    forecast_90 = daily_avg * 90
    
    # Adjust based on trend (more significant over longer period)
    if monthly_pattern["trend"] == "increasing":
        forecast_90 *= 1.10  # 10% increase
    elif monthly_pattern["trend"] == "decreasing":
        forecast_90 *= 0.90  # 10% decrease
    
    return {
        "forecast_days": 90,
        "predicted_amount": round(forecast_90, 2),
        "daily_average": round(daily_avg, 2),
        "confidence_score": min(100, 100 - (monthly_pattern["volatility"] / 100)),
        "trend": monthly_pattern["trend"],
        "basis": "historical_average"
    }


def forecast_by_category(user_id: int, days: int = 30) -> List[Dict]:
    """Forecast spending for all categories"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get unique categories
    cursor.execute("""
        SELECT DISTINCT category FROM expenses WHERE user_id = ?
    """, (user_id,))
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    forecasts = []
    for category in categories:
        if days == 30:
            forecast = forecast_30_days(user_id, category)
        else:
            forecast = forecast_90_days(user_id, category)
        
        forecast["category"] = category
        forecasts.append(forecast)
    
    return sorted(forecasts, key=lambda x: x["predicted_amount"], reverse=True)


def detect_anomalies(user_id: int, category: str = None) -> List[Dict]:
    """Detect unusual spending patterns"""
    data = get_historical_spending(user_id, category, days=30)
    
    if not data:
        return []
    
    # Calculate daily spending
    daily_totals = {}
    for date, amount, cat in data:
        if date not in daily_totals:
            daily_totals[date] = 0
        daily_totals[date] += amount
    
    amounts = list(daily_totals.values())
    
    if len(amounts) < 3:
        return []
    
    mean = statistics.mean(amounts)
    stdev = statistics.stdev(amounts) if len(amounts) > 1 else 0
    
    # Find anomalies (spending > mean + 2*stdev)
    anomalies = []
    threshold = mean + (2 * stdev)
    
    for date, total in daily_totals.items():
        if total > threshold:
            anomalies.append({
                "date": date,
                "amount": total,
                "deviation": round(((total - mean) / mean * 100), 2) if mean > 0 else 0,
                "severity": "high" if total > mean + (3 * stdev) else "medium"
            })
    
    return sorted(anomalies, key=lambda x: x["amount"], reverse=True)


def get_spending_velocity(user_id: int, days: int = 30) -> Dict:
    """Calculate how fast user is spending money"""
    data = get_historical_spending(user_id, days=days)
    
    if not data:
        return {"velocity": 0, "status": "no_data", "total_period": 0}
    
    total_spent = sum(amount for _, amount, _ in data)
    daily_avg = total_spent / days if days > 0 else 0
    
    # Compare to previous period
    conn = get_connection()
    cursor = conn.cursor()
    
    date_limit_prev = (datetime.now() - timedelta(days=days*2)).strftime("%Y-%m-%d")
    date_limit_curr = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    
    cursor.execute("""
        SELECT SUM(amount) FROM expenses
        WHERE user_id = ? AND date >= ? AND date < ?
    """, (user_id, date_limit_prev, date_limit_curr))
    
    prev_total = cursor.fetchone()[0] or 0
    conn.close()
    
    prev_daily_avg = prev_total / days if days > 0 else 0
    
    if prev_daily_avg == 0:
        velocity_change = "no_previous_data"
    else:
        velocity_pct = ((daily_avg - prev_daily_avg) / prev_daily_avg * 100)
        if abs(velocity_pct) < 5:
            velocity_change = "stable"
        elif velocity_pct > 0:
            velocity_change = f"increasing ({velocity_pct:.1f}%)"
        else:
            velocity_change = f"decreasing ({velocity_pct:.1f}%)"
    
    return {
        "velocity": round(daily_avg, 2),
        "status": velocity_change,
        "total_period": round(total_spent, 2)
    }


def save_forecast(user_id: int, forecast_type: str, forecast_days: int, 
                  category: str, predicted_amount: float, confidence_score: float):
    """Save forecast to database"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO forecasts (user_id, forecast_type, forecast_days, category, predicted_amount, confidence_score)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, forecast_type, forecast_days, category, predicted_amount, confidence_score))
    
    conn.commit()
    conn.close()
