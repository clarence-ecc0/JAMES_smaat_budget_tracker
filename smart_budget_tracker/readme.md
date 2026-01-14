# smaat tracker - Personal Finance Management Platform

A modern, intelligent personal finance management application with AI-powered recommendations, schedule integration, and advanced forecasting capabilities.

## Features

### Core Features
- **Transaction Management**: Track income and expenses with detailed categorization
- **Budget Management**: Set monthly budget limits by category with real-time tracking
- **Dashboard**: Comprehensive financial overview with key metrics and recent transactions

### Advanced Features

#### 1. **30 & 90 Day Spending Forecasts** 🚀
- Predict future spending based on historical patterns
- Automatic trend detection (increasing/decreasing spending)
- Confidence scores for forecast accuracy
- Category-level forecasts to identify which categories need attention
- Spending velocity analysis to monitor how fast you're spending

#### 2. **AI Financial Advisor** 🤖
- Schedule-aware financial recommendations
- Anomaly detection for unusual spending patterns
- Budget utilization alerts
- Personalized savings tips
- Real-time recommendations based on:
  - Spending patterns and trends
  - Upcoming scheduled events
  - Budget status by category
  - Historical spending velocity

#### 3. **Calendar & Schedule Integration** 📅
- Add upcoming bills, events, deadlines, travel plans, and personal obligations
- Track multiple event types:
  - Financial obligations (rent, insurance, subscriptions)
  - Personal events (birthdays, celebrations)
  - Travel and social activities
  - Academic schedules
  - Incoming income
- Estimated cost tracking for financial planning
- Full event descriptions and details

#### 4. **Schedule-Aware Financial Advisor** 🎯
- AI analyzes your calendar to provide contextual recommendations
- Example scenarios:
  - Travel next week → suggests budget adjustments
  - Rent due soon → advises reduced discretionary spending
  - Exams coming → detects reduced transport usage
  - Celebrations planned → forecasts entertainment spending
- Combines multiple data sources:
  - Schedule events and their estimated costs
  - Historical spending patterns
  - Spending anomalies
  - Budget utilization
  - Forecasting models

#### 5. **Authentication & Security** 🔒
- **Multi-method signup**: Email, phone number (worldwide), or future Google OAuth
- **Verification system**: 6-digit verification codes sent via email/SMS
- **Safety PIN**: 4-digit PIN for login (only PIN required, no password)
- **Secure credential storage**: Hashed passwords and encrypted bank credentials
- **Session management**: 24-hour secure sessions

#### 6. **Bank Integration** (Coming Soon) 🏦
- Connect with bank apps for automatic transaction imports
- Optional feature - fully manual if preferred
- Encrypted credential storage
- Automatic categorization of imported transactions
- Secure data handling with user data protection

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Setup

1. **Clone or download the project**
```bash
cd smart_budget_tracker
```

2. **Create a virtual environment**
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python main.py
```

The app will be available at `http://localhost:8000`

## Usage

### Getting Started

1. **Sign Up**
   - Go to `/signup`
   - Choose email or phone verification
   - Enter verification code
   - Set your 4-digit safety PIN
   - Done! Your account is created

2. **Login**
   - Go to `/login`
   - Enter your email or phone
   - Enter your 4-digit PIN
   - Access your dashboard

### Navigation

- **Dashboard**: Overview of your financial status
- **Transactions**: Add and manage income/expenses
- **Categories**: Create budgets and track spending by category
- **Forecasts**: View 30 & 90-day spending predictions
- **Calendar**: Manage upcoming events and obligations
- **AI Advisor**: Get personalized financial recommendations
- **Settings**: App configuration and data management

### Key Workflows

#### Adding Transactions
1. Go to Transactions
2. Fill in the form:
   - Description
   - Amount
   - Type (Expense/Income)
   - Category
   - Date
3. Click "Add Transaction"

#### Creating Categories
1. Go to Categories
2. Enter category name
3. Set monthly budget limit
4. Click "Save Category"

#### Scheduling Events
1. Go to Calendar
2. Fill in event details:
   - Title
   - Type (Financial, Personal, Travel, etc.)
   - Start and end dates
   - Estimated cost
   - Category (for budget tracking)
3. Click "Add to Schedule"

#### Getting AI Recommendations
1. Go to AI Advisor
2. View personalized recommendations with:
   - Priority levels (High, Medium, Low)
   - Action items to take
   - Impact on your budget
   - Basis for recommendation
3. Use recommendations to optimize spending

#### Viewing Forecasts
1. Go to Forecasts
2. View:
   - 30-day spending prediction
   - 90-day spending prediction
   - Spending velocity (daily burn rate)
   - Category-level forecasts
   - Confidence scores

## Database Schema

### User Management
- `users`: User accounts with verification and PIN
- Authentication methods: Email, Phone

### Financial Data
- `expenses`: All expense transactions
- `income`: Income transactions
- `categories`: Budget categories with monthly limits

### Schedule & Events
- `schedule`: Upcoming events, bills, and obligations

### AI & Forecasting
- `forecasts`: Generated spending forecasts
- `ai_recommendations`: Personalized advisor recommendations
- `bank_integrations`: Connected bank accounts (future)

## Security Features

1. **PIN-based Authentication**: 4-digit PIN instead of complex passwords
2. **Encrypted Storage**: Sensitive data encrypted in database
3. **Session Management**: 24-hour secure sessions with tokens
4. **User Isolation**: All data is user-specific
5. **Email Verification**: Verification codes for account creation
6. **No Direct Password Storage**: Uses hashing (SHA-256)

## API Endpoints

### Authentication
- `GET /signup` - Sign up page
- `POST /signup/initiate` - Start signup process
- `POST /signup/verify` - Verify and create account
- `GET /login` - Login page
- `POST /login/identify` - Identify user
- `POST /login/verify-pin` - Verify PIN and login
- `GET /logout` - Logout

### Transactions & Budget
- `GET /transactions` - View transactions
- `POST /transactions/add` - Add transaction
- `GET /categories` - View categories
- `POST /categories/add` - Add/update category

### Forecasting
- `GET /forecasts` - View spending forecasts

### Schedule & Calendar
- `GET /calendar` - View calendar
- `POST /calendar/add` - Add event

### AI Advisor
- `GET /advisor` - View recommendations
- `POST /advisor/dismiss/{id}` - Dismiss recommendation

### Dashboard
- `GET /` - Dashboard
- `GET /settings` - Settings page
- `POST /settings/reset` - Reset all data

## Configuration

### Environment Variables
Create a `.env` file (future support):
```
ENCRYPTION_KEY=your-encryption-key
DATABASE_PATH=data/budget.db
```

### Customization
- Modify CSS in `/static/css/style.css`
- Update colors and fonts
- Customize forecasting algorithms in `services/forecasting.py`
- Adjust AI recommendations in `services/ai_advisor.py`

## Forecasting Algorithm

The forecasting system uses:
1. **Historical averages**: Average daily/monthly spending
2. **Trend analysis**: Detecting increasing/decreasing patterns
3. **Volatility scoring**: Measuring spending consistency
4. **Anomaly detection**: Identifying unusual transactions
5. **Confidence scoring**: Reliability of predictions

## AI Advisor Algorithm

The AI Advisor generates recommendations based on:
1. **Schedule analysis**: Upcoming events and obligations
2. **Budget tracking**: Category utilization vs limits
3. **Anomaly detection**: Unusual spending patterns
4. **Spending velocity**: Rate of spending changes
5. **Historical patterns**: Category-level insights

## Troubleshooting

### Port Already in Use
```bash
# Change the port in main.py:
# uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
```

### Database Errors
```bash
# Delete the database and restart:
# rm -r data/budget.db
```

### Missing Dependencies
```bash
pip install -r requirements.txt --upgrade
```

## Future Enhancements

- [ ] Bank account integration with automatic imports
- [ ] Google OAuth login
- [ ] Multi-currency support
- [ ] Recurring transactions
- [ ] Goals and savings tracking
- [ ] Receipt image uploads
- [ ] Detailed expense analytics
- [ ] Budget reports and exports
- [ ] Mobile app
- [ ] Machine learning improvements

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review the code comments
3. Check logs in the console

## License

MIT License - Feel free to use and modify

## Version

Current Version: 1.0.0
Last Updated: January 2026
