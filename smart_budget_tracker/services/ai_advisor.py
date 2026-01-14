"""
AI-powered financial advisor with schedule awareness
"""
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict
from database import get_connection
from services.forecasting import (
    forecast_30_days, forecast_90_days, detect_anomalies,
    get_spending_velocity, calculate_monthly_pattern
)


def get_schedule_upcoming(user_id: int, days: int = 30) -> List[Dict]:
    """Get upcoming schedule events"""
    conn = get_connection()
    cursor = conn.cursor()
    
    today = datetime.now().strftime("%Y-%m-%d")
    future_date = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
    
    cursor.execute("""
        SELECT id, title, event_type, start_date, estimated_cost, category
        FROM schedule
        WHERE user_id = ? AND start_date >= ? AND start_date <= ?
        ORDER BY start_date
    """, (user_id, today, future_date))
    
    events = []
    for row in cursor.fetchall():
        events.append({
            "id": row[0],
            "title": row[1],
            "type": row[2],
            "date": row[3],
            "cost": row[4],
            "category": row[5]
        })
    
    conn.close()
    return events


def get_category_budget_utilization(user_id: int) -> Dict[str, Dict]:
    """Get current budget utilization by category"""
    conn = get_connection()
    cursor = conn.cursor()
    
    current_month = datetime.now().strftime("%Y-%m")
    
    cursor.execute("""
        SELECT c.name, c.monthly_limit, IFNULL(SUM(e.amount), 0) as spent
        FROM categories c
        LEFT JOIN expenses e ON c.name = e.category AND e.user_id = c.user_id AND strftime('%Y-%m', e.date) = ?
        WHERE c.user_id = ?
        GROUP BY c.id, c.name, c.monthly_limit
    """, (current_month, user_id))
    
    utilization = {}
    for row in cursor.fetchall():
        category, limit, spent = row
        utilization[category] = {
            "limit": limit,
            "spent": spent,
            "remaining": limit - spent,
            "percent": (spent / limit * 100) if limit > 0 else 0
        }
    
    conn.close()
    return utilization


def analyze_schedule_impact(user_id: int) -> List[Dict]:
    """Analyze how upcoming schedule affects budget"""
    upcoming = get_schedule_upcoming(user_id, days=30)
    recommendations = []
    
    if not upcoming:
        return recommendations
    
    # Group by category
    category_costs = {}
    for event in upcoming:
        cat = event.get("category", "Other")
        if cat not in category_costs:
            category_costs[cat] = []
        category_costs[cat].append(event)
    
    utilization = get_category_budget_utilization(user_id)
    
    # Generate recommendations based on scheduled events
    for category, events in category_costs.items():
        total_scheduled = sum(e["cost"] for e in events)
        
        if category in utilization:
            remaining = utilization[category]["remaining"]
            percent = utilization[category]["percent"]
            
            if total_scheduled > remaining:
                recommendations.append({
                    "type": "budget_warning",
                    "title": f"Budget Alert: {category}",
                    "description": f"You have {len(events)} upcoming {category} events totaling ₦{total_scheduled:.2f}, but only ₦{remaining:.2f} remaining in budget",
                    "priority": "high",
                    "based_on": "schedule",
                    "action": f"Reduce discretionary spending or adjust budget for {category}"
                })
            elif percent > 70:
                recommendations.append({
                    "type": "budget_caution",
                    "title": f"Caution: {category} Usage High",
                    "description": f"You're already at {percent:.1f}% of {category} budget with {len(events)} upcoming events",
                    "priority": "medium",
                    "based_on": "schedule",
                    "action": f"Monitor {category} spending carefully"
                })
    
    return recommendations


def detect_spending_anomalies_ai(user_id: int) -> List[Dict]:
    """Detect anomalies and convert to recommendations"""
    anomalies = detect_anomalies(user_id)
    recommendations = []
    
    for anomaly in anomalies[:3]:  # Top 3 anomalies
        recommendations.append({
            "type": "anomaly_detected",
            "title": "Unusual Spending Detected",
            "description": f"On {anomaly['date']}, you spent ₦{anomaly['amount']:.2f}, which is {anomaly['deviation']:.1f}% above your average",
            "priority": anomaly["severity"],
            "based_on": "anomaly_detection",
            "action": "Review this transaction - was it expected?"
        })
    
    return recommendations


def generate_savings_tips(user_id: int) -> List[Dict]:
    """Generate personalized savings tips"""
    conn = get_connection()
    cursor = conn.cursor()
    
    recommendations = []
    
    # Tip 1: Identify high-spending categories
    cursor.execute("""
        SELECT category, SUM(amount) as total
        FROM expenses
        WHERE user_id = ?
        GROUP BY category
        ORDER BY total DESC
        LIMIT 3
    """, (user_id,))
    
    top_categories = cursor.fetchall()
    if top_categories:
        top_cat = top_categories[0]
        recommendations.append({
            "type": "savings_opportunity",
            "title": f"Review {top_cat[0]} Spending",
            "description": f"Your highest spending category is {top_cat[0]} at ₦{top_cat[1]:.2f}. Look for opportunities to reduce here",
            "priority": "medium",
            "based_on": "category_analysis",
            "action": f"Audit {top_cat[0]} expenses for cost reductions"
        })
    
    # Tip 2: Suggest budget review if spending is erratic
    velocity = get_spending_velocity(user_id, 30)
    if "increasing" in str(velocity.get("status", "")):
        recommendations.append({
            "type": "budget_review",
            "title": "Spending is Increasing",
            "description": f"Your spending velocity is {velocity['status']}. Consider reviewing your budget",
            "priority": "medium",
            "based_on": "spending_velocity",
            "action": "Review recent expenses and adjust budget if needed"
        })
    
    conn.close()
    return recommendations


def generate_recovery_plan(user_id: int) -> List[Dict]:
    """Generate detailed recovery plan for overspending situations"""
    conn = get_connection()
    cursor = conn.cursor()
    recommendations = []
    
    # Get total income
    cursor.execute("""
        SELECT IFNULL(SUM(amount), 0) FROM income WHERE user_id = ?
    """, (user_id,))
    total_income = cursor.fetchone()[0]
    
    # Get total expenses
    cursor.execute("""
        SELECT IFNULL(SUM(amount), 0) FROM expenses WHERE user_id = ?
    """, (user_id,))
    total_expenses = cursor.fetchone()[0]
    
    # Check if overspending overall
    if total_expenses > total_income:
        deficit = total_expenses - total_income
        
        # Get spending by category to suggest cuts
        cursor.execute("""
            SELECT category, SUM(amount) as total, COUNT(*) as transactions
            FROM expenses
            WHERE user_id = ?
            GROUP BY category
            ORDER BY total DESC
            LIMIT 5
        """, (user_id,))
        
        categories = cursor.fetchall()
        
        # Build specific recovery plan
        recovery_actions = []
        total_to_cut = deficit
        
        for cat, amount, count in categories:
            if total_to_cut <= 0:
                break
            
            # Suggest 20-30% cut from high-spending categories
            suggested_cut = min(amount * 0.25, total_to_cut)
            new_target = amount - suggested_cut
            daily_target = new_target / 30
            
            recovery_actions.append(f"• Cut {cat} by ₦{suggested_cut:.0f} → Target: ₦{new_target:.0f}/month (₦{daily_target:.0f}/day)")
            total_to_cut -= suggested_cut
        
        recommendations.append({
            "type": "financial_crisis",
            "title": "⚠️ URGENT: You're Overspending",
            "description": f"You've spent ₦{total_expenses:.2f} but only earned ₦{total_income:.2f}. You're ₦{deficit:.2f} over budget. Here's your recovery plan:",
            "priority": "high",
            "based_on": "total_balance",
            "action": "\n".join([
                "IMMEDIATE ACTIONS:",
                *recovery_actions,
                f"• Freeze all non-essential spending for 2 weeks",
                f"• Daily spending limit: ₦{(total_income / 30):.0f} (only essentials)",
                f"• Goal: Save ₦{deficit:.0f} to break even"
            ])
        })
    
    # Check for categories with zero spending (good habits)
    cursor.execute("""
        SELECT name FROM categories 
        WHERE user_id = ? AND id NOT IN (
            SELECT DISTINCT category FROM expenses WHERE user_id = ?
        )
        LIMIT 3
    """, (user_id, user_id))
    
    unused_cats = cursor.fetchall()
    if unused_cats and total_expenses <= total_income:
        cat_names = ", ".join([c[0] for c in unused_cats])
        recommendations.append({
            "type": "good_habit",
            "title": "✅ Great Self-Control!",
            "description": f"You haven't spent anything on {cat_names}. Keep it up!",
            "priority": "low",
            "based_on": "spending_behavior",
            "action": "Maintain this discipline to build savings faster"
        })
    
    conn.close()
    return recommendations


def generate_smart_reallocation_advice(user_id: int) -> List[Dict]:
    """Suggest how to reallocate budget from low-use to high-need categories"""
    conn = get_connection()
    cursor = conn.cursor()
    recommendations = []
    
    utilization = get_category_budget_utilization(user_id)
    
    # Find underutilized categories (< 50% used)
    underused = [(cat, data) for cat, data in utilization.items() if data["percent"] < 50 and data["limit"] > 0]
    
    # Find overutilized categories (> 100% used)
    overused = [(cat, data) for cat, data in utilization.items() if data["percent"] > 100]
    
    if underused and overused:
        # Suggest reallocation
        source_cat = underused[0][0]
        source_available = underused[0][1]["remaining"]
        
        target_cat = overused[0][0]
        target_deficit = abs(overused[0][1]["remaining"])
        
        transfer_amount = min(source_available * 0.5, target_deficit)
        
        recommendations.append({
            "type": "budget_reallocation",
            "title": f"💡 Smart Budget Adjustment",
            "description": f"You're underutilizing {source_cat} (only {underused[0][1]['percent']:.0f}% used) but overspending in {target_cat}.",
            "priority": "medium",
            "based_on": "budget_optimization",
            "action": f"Transfer ₦{transfer_amount:.0f} from {source_cat} budget to {target_cat}. This will cover the deficit and still leave you buffer in {source_cat}."
        })
    
    conn.close()
    return recommendations


def schedule_aware_recommendations(user_id: int) -> List[Dict]:
    """Generate schedule-aware financial recommendations"""
    recommendations = []
    
    # 1. Schedule impact analysis
    schedule_recs = analyze_schedule_impact(user_id)
    recommendations.extend(schedule_recs)
    
    # 2. Velocity-based spending alerts
    velocity = get_spending_velocity(user_id, 30)
    if velocity and "change" in velocity:
        change_percent = velocity.get("change", 0)
        if change_percent > 30:  # Spending increased by more than 30%
            # Get average daily spending
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT AVG(daily_total) FROM (
                    SELECT DATE(date) as day, SUM(amount) as daily_total
                    FROM expenses
                    WHERE user_id = ? AND date >= date('now', '-30 days')
                    GROUP BY day
                )
            """, (user_id,))
            avg_daily = cursor.fetchone()[0] or 0
            target_daily = avg_daily * 0.7  # Cut by 30%
            conn.close()
            
            recommendations.append({
                "type": "velocity_warning",
                "title": "⚠️ Spending Accelerating Fast",
                "description": f"Your spending increased {change_percent:.0f}% this month. This trend will blow your budget.",
                "priority": "high",
                "based_on": "spending_velocity",
                "action": f"FREEZE non-essential purchases for 2 weeks. Target max ₦{target_daily:.0f}/day (30% reduction). Review all subscriptions and recurring charges. This will stabilize your budget before it's too late."
            })
        elif change_percent > 15:  # Moderate increase
            recommendations.append({
                "type": "velocity_caution",
                "title": "Spending Trending Up",
                "description": f"Spending increased {change_percent:.0f}% compared to last month.",
                "priority": "medium",
                "based_on": "spending_velocity",
                "action": "Monitor closely for next 7 days. Identify what's driving the increase and cut non-essentials by 15% to get back on track."
            })
    
    # 3. Anomaly detection
    anomaly_recs = detect_spending_anomalies_ai(user_id)
    recommendations.extend(anomaly_recs)
    
    # 3. Savings tips
    tips = generate_savings_tips(user_id)
    recommendations.extend(tips)
    
    # 4. Forecast-based recommendations
    forecast_30 = forecast_30_days(user_id)
    if forecast_30["confidence_score"] > 60:
        recommendations.append({
            "type": "forecast_based",
            "title": "30-Day Spending Forecast",
            "description": f"Based on your spending history, expect to spend approximately ₦{forecast_30['predicted_amount']:.2f} in the next 30 days ({forecast_30['trend']} trend)",
            "priority": "low",
            "based_on": "forecasting",
            "action": "Use this forecast to plan your budget"
        })

    # 5. Real-time budget rescue advice for overages
    utilization = get_category_budget_utilization(user_id)
    for cat, data in utilization.items():
        if data["percent"] >= 100:
            over = data["spent"] - data["limit"]
            daily_target = max(0, (data["limit"] - data["spent"]) / 7) if data["limit"] > 0 else 0
            recommendations.append({
                "type": "overspend_alert",
                "title": f"Over budget in {cat}",
                "description": f"You exceeded {cat} by ₦{over:.2f}. Reduce non-essential spend immediately.",
                "priority": "high",
                "based_on": "budget_utilization",
                "action": f"Pause discretionary {cat} spend for a week and keep daily {cat} under ₦{daily_target:.0f}. Redirect savings to this category to get back on track."
            })
        elif data["percent"] >= 80:
            remaining = data["limit"] - data["spent"]
            recommendations.append({
                "type": "overspend_warning",
                "title": f"Close to limit: {cat}",
                "description": f"{cat} is at {data['percent']:.0f}% of its limit.",
                "priority": "medium",
                "based_on": "budget_utilization",
                "action": f"Cap {cat} to ₦{remaining:.0f} for the rest of the month; shift any new {cat} costs to lower-spend categories."
            })
    
    # 6. Overall financial health recovery plan
    recovery_recs = generate_recovery_plan(user_id)
    recommendations.extend(recovery_recs)
    
    # 7. Smart budget reallocation suggestions
    reallocation_recs = generate_smart_reallocation_advice(user_id)
    recommendations.extend(reallocation_recs)

    return recommendations


def save_recommendation(user_id: int, recommendation: Dict):
    """Save recommendation to database"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO ai_recommendations 
        (user_id, recommendation_type, title, description, priority, based_on)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        recommendation.get("type"),
        recommendation.get("title"),
        recommendation.get("description"),
        recommendation.get("priority"),
        recommendation.get("based_on")
    ))
    
    conn.commit()
    conn.close()


def get_active_recommendations(user_id: int, limit: int = 10) -> List[Dict]:
    """Get active recommendations for user"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, recommendation_type, title, description, priority, based_on, created_at
        FROM ai_recommendations
        WHERE user_id = ? AND dismissed = 0
        ORDER BY 
            CASE WHEN priority = 'high' THEN 1
                 WHEN priority = 'medium' THEN 2
                 ELSE 3 END,
            created_at DESC
        LIMIT ?
    """, (user_id, limit))
    
    recommendations = []
    for row in cursor.fetchall():
        recommendations.append({
            "id": row[0],
            "type": row[1],
            "title": row[2],
            "description": row[3],
            "priority": row[4],
            "based_on": row[5],
            "created_at": row[6]
        })
    
    conn.close()
    return recommendations


def dismiss_recommendation(recommendation_id: int):
    """Mark recommendation as dismissed"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        UPDATE ai_recommendations
        SET dismissed = 1
        WHERE id = ?
    """, (recommendation_id,))
    
    conn.commit()
    conn.close()
