# Smart Budget Tracker - AI Agent Instructions

## Project Overview
Smart Budget Tracker is a Streamlit-based personal finance application for expense/income tracking, analytics, forecasting, and spending recommendations. The stack uses SQLite for data persistence and pandas for analytics.

## Architecture & Data Flow

### Three-Layer Structure
1. **UI Layer** (`app.py`): Streamlit frontend - runs with `streamlit run app.py`
2. **Data Layer** (`database.py`): SQLite ORM operations using sqlite-utils
3. **Service Layer** (`services/`): Business logic separated into:
   - `analytics.py`: Calculate spending patterns, category summaries, trends
   - `forecasting.py`: Predict future expenses using historical data
   - `recommendations.py`: Suggest budget adjustments based on patterns

### Database Schema (Defined in `database.py`)
```
expenses: id, amount, category, description, date
income: id, amount, source, date
categories: id, name, monthly_limit
```
**Key Pattern**: Tables auto-create on first run; always check if table exists before querying.

### Data Models
`models.py` should define Pydantic or dataclass models for:
- Transaction (expense/income record)
- Category (with monthly_limit enforcement)
- BudgetSummary (aggregated analytics)

## Development Workflow

### Setup & Running
```bash
pip install -r requirements.txt
streamlit run app.py  # Frontend runs on http://localhost:8501
```

### Key Files to Modify
- **Adding UI features**: Expand `app.py` with `st.sidebar()`, `st.metric()`, `st.chart()` components
- **Adding data operations**: Implement in `database.py` using sqlite-utils (connection already established in constructor)
- **Adding calculations**: Implement service functions in `services/` and import into `app.py`

## Code Patterns & Conventions

### Database Access Pattern
```python
# database.py usage
from database import Database
db = Database()
db.add_expense(amount, category, description, date)
expenses = db.get_expenses_by_category("Food")
```
Always handle empty table results gracefully - check `len(results) > 0` before aggregating.

### Streamlit State Management
Use `@st.cache_data` for expensive operations like forecasting calculations:
```python
@st.cache_data
def get_spending_forecast(months=6):
    return forecasting_service.predict(months)
```

### Service Functions
Services return Python objects/lists, not Streamlit-rendered output. Always separate calculation from visualization.

### Error Handling
- Invalid date formats: `datetime.strptime(date_str, "%Y-%m-%d")` with try-except
- Missing categories: Add to categories table before expense insertion
- Division by zero in analytics: Check non-zero denominators before calculations

## Integration Points

### External Dependencies
- **Streamlit**: All UI components; restart app after code changes
- **pandas**: Data aggregation in services; use `.groupby()` for category analysis
- **matplotlib**: Charts embedded via `st.pyplot()` for time-series forecasting
- **sqlite-utils**: Database ORM; preferred over raw SQL

### Cross-Component Communication
1. UI calls database to fetch/store records
2. UI calls services, passing raw database results or date ranges
3. Services return aggregated data structures (lists/dicts)
4. UI renders results using Streamlit components

## Critical Implementation Details

- **Date Handling**: Always store as ISO format (YYYY-MM-DD) in database for consistency across date filtering
- **Category Validation**: Expenses must reference existing category IDs; add category creation UI before expense tracking
- **Monthly Limits**: When adding expense, check if new total exceeds monthly_limit for that category
- **Recurring Income**: Not yet implemented - forecast service should account for regular income patterns once added
- **Data Persistence**: SQLite file location defined in Database class constructor (check `database.py` for path)

## Testing & Debugging

- Use Streamlit's debug mode: `streamlit run app.py --logger.level=debug`
- Test database operations in isolation with:
  ```bash
  python -c "from database import Database; db = Database(); print(db.get_all_expenses())"
  ```
- Clear Streamlit cache during development: Delete `.streamlit/cache.db` folder or use sidebar button

## When Extending the Project

1. **New Feature Checklist**:
   - Add schema table to `database.py` if new data type
   - Implement CRUD operations in `database.py`
   - Add calculations in appropriate `services/` file
   - Add UI in `app.py` using Streamlit components
   - Add model definitions in `models.py`

2. **Avoid These Patterns**:
   - Raw SQL queries (use sqlite-utils)
   - Streamlit rendering inside service functions
   - Hardcoded database paths (use configuration)
   - Missing null checks on aggregations

