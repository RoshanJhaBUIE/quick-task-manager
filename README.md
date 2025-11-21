# 🎯 Habit Accountability Tracker

A powerful habit tracking system with **financial penalties** to keep you accountable. Integrated with Telegram for seamless tracking of:

- **📸 Wake-up Photos**: Upload by 6:10 AM IST or pay ₹50
- **🚬 Cigarette Tracking**: Each cigarette = ₹300 penalty
- **📊 Statistics**: Track your progress over time
- **🤖 Telegram Bot**: All interactions through Telegram

## ✨ Features

### 🎯 Accountability System
- **Automatic Penalties**: Financial consequences for missed habits
- **Daily Reminders**: Bot checks for wake-up photo at 6:10 AM IST
- **Honest Tracking**: Self-report cigarettes with immediate penalties
- **Progress Monitoring**: Track success rates and improvement over time

### 🤖 Telegram Bot
- **Photo Uploads**: Send wake-up photos directly to bot
- **Commands**: `/status`, `/stats`, `/cigarette`, `/smoke`
- **Notifications**: Get alerts when penalties are applied
- **Private & Secure**: Only responds to your User ID

### 📊 Analytics & Reporting
- **Daily Summary**: See today's photo status, cigarettes, penalties
- **30-Day Statistics**: Track trends and success rates
- **REST API**: Access data programmatically
- **SQLite Database**: All data stored locally

### 🔧 Technical Stack
- **Backend**: FastAPI with async/await
- **Bot**: python-telegram-bot with webhooks
- **Scheduler**: APScheduler for daily checks at 6:10 AM
- **Database**: SQLite for persistent storage
- **Timezone**: Fully IST (Asia/Kolkata) aware

## 🚀 Quick Start

### Option 1: One-Command Start (Recommended)

```bash
./start.sh
```

This will:
1. Create virtual environment
2. Install dependencies
3. Start the server
4. Launch Telegram bot

### Option 2: Manual Setup

See **[QUICK_START.md](QUICK_START.md)** for step-by-step instructions.

### Prerequisites

Before running, you need:
1. **Telegram Bot Token** - Get from [@BotFather](https://t.me/BotFather)
2. **Your Telegram User ID** - Get from [@userinfobot](https://t.me/userinfobot)

Create `backend/.env`:
```env
TELEGRAM_BOT_TOKEN=your_token_here
TELEGRAM_USER_ID=your_user_id_here
```

## 📱 Telegram Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Initialize bot and see welcome message |
| `/help` | Show all available commands |
| `/status` | Get today's summary (photo, cigarettes, penalties) |
| `/stats` | Get last 30 days statistics |
| `/cigarette [note]` | Log a cigarette with optional note |
| `/smoke [note]` | Same as /cigarette |
| Send photo | Log wake-up photo |

## 🌐 REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| GET | `/api/habit/today` | Get today's habit summary |
| GET | `/api/habit/stats?days=30` | Get statistics for N days |
| POST | `/api/habit/cigarette` | Manually log a cigarette |

### Example API Response

**GET /api/habit/today**
```json
{
  "date": "2025-11-21",
  "wake_up_photo_uploaded": true,
  "cigarettes_count": 0,
  "total_penalty": 0
}
```

**GET /api/habit/stats**
```json
{
  "period_days": 30,
  "total_penalty": 450,
  "wake_up_success_count": 27,
  "wake_up_success_rate": 90.0,
  "total_cigarettes": 5,
  "avg_cigarettes_per_day": 0.2,
  "recent_days": [...]
}
```

## 🔍 How It Works

### Wake-up Photo System
1. **You**: Send a photo to the bot before 6:10 AM IST
2. **Bot**: Confirms receipt and logs it
3. **System**: At 6:10 AM, checks if photo was uploaded
4. **Result**: 
   - ✅ Photo found → No penalty, great job!
   - ❌ No photo → ₹50 penalty applied + notification sent

### Cigarette Tracking
1. **You**: Send `/cigarette` command when you smoke
2. **Bot**: Immediately logs it and applies ₹300 penalty
3. **System**: Tracks count and total penalties
4. **Result**: Financial accountability helps reduce smoking

### Progress Tracking
- Use `/status` to see today's performance
- Use `/stats` to see 30-day trends
- View web dashboard at http://localhost:8000/docs

## 🧪 Testing

Before setting up Telegram, test the system:

```bash
cd backend
python test_habit_tracker.py
```

This will verify:
- ✅ Database operations
- ✅ Penalty calculations
- ✅ Statistics generation
- ✅ Wake-up photo logging

## 🚀 Deployment

### Local Server (Recommended for Personal Use)

Keep running on your computer or Raspberry Pi:

```bash
cd backend
gunicorn main:app -w 1 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

**Important**: Use `-w 1` (single worker) to prevent duplicate scheduled jobs.

### Cloud Deployment (Render, Heroku, Railway)

1. **Push to GitHub** (`.env` should be in `.gitignore`)
2. **Create new web service** on your platform
3. **Set environment variables**:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_USER_ID`
4. **Deploy** with start command:
   ```bash
   cd backend && gunicorn main:app -w 1 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT
   ```

### Docker Deployment

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## ⚙️ Customization

### Change Penalty Amounts

Edit `backend/habit_tracker.py`:
```python
WAKE_UP_PENALTY = 50      # Your amount
CIGARETTE_PENALTY = 300   # Your amount
```

### Change Wake-up Time

Edit `backend/habit_tracker.py`:
```python
WAKE_UP_DEADLINE = time(6, 10, 0)  # (hour, minute, second)
```

### Change Timezone

Edit `backend/habit_tracker.py`:
```python
IST = pytz.timezone('Asia/Kolkata')  # Your timezone
```

## 📖 Documentation

- **[QUICK_START.md](QUICK_START.md)** - Get started in 5 minutes
- **[HABIT_TRACKER_SETUP.md](HABIT_TRACKER_SETUP.md)** - Complete setup guide
- **[API Docs](http://localhost:8000/docs)** - Interactive API documentation (when running)

## 📊 Database Schema

SQLite database with 4 tables:

- **wake_up_photos** - Daily photo uploads with timestamps
- **cigarette_logs** - Each cigarette with date/time
- **penalties** - All financial penalties applied
- **daily_summary** - Aggregated daily statistics

## 🔒 Privacy & Security

- ✅ **Private Bot**: Only responds to your Telegram User ID
- ✅ **Local Storage**: All data stored in local SQLite database
- ✅ **No Cloud Storage**: Photos not saved, only metadata
- ✅ **Secure Token**: Keep your bot token secret (in `.env`)

## 💡 Tips for Success

1. **Set a phone alarm** for 6:00 AM as a reminder
2. **Add bot to favorites** in Telegram for quick access
3. **Be honest** - System only works with honest tracking
4. **Review progress weekly** - Use `/stats` to see trends
5. **Celebrate wins** - Every penalty-free day is progress!

## 🆘 Troubleshooting

### Bot not responding
- ✓ Check server is running (`./start.sh`)
- ✓ Verify `TELEGRAM_BOT_TOKEN` is correct
- ✓ Verify `TELEGRAM_USER_ID` matches your ID

### Penalties not being applied
- ✓ Server must be running 24/7
- ✓ Check logs at 6:10 AM IST
- ✓ Verify timezone is set to IST

### Database errors
- ✓ Check `habit_tracker.db` exists and is writable
- ✓ Check disk space
- ✓ Delete database to reset (loses all data!)

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend Framework | FastAPI 0.115+ |
| Bot Framework | python-telegram-bot 21.0+ |
| Database | SQLite 3 |
| Scheduler | APScheduler 3.10+ |
| Timezone | pytz |
| Server | Uvicorn / Gunicorn |
| Language | Python 3.11+ |

## 📝 License

MIT License - Feel free to use and modify for personal use.

## 🤝 Contributing

This is a personal accountability tool. Feel free to fork and customize for your own needs!

## ⭐ Acknowledgments

Built with accountability in mind. Stay disciplined, stay healthy! 💪
