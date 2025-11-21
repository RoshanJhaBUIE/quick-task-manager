# Habit Accountability Tracker - Setup Guide

## Overview

This system helps you build better habits through financial accountability:

- **📸 Wake-up Photo**: Upload a photo by **6:10 AM IST** to avoid **₹50 penalty**
- **🚬 Cigarette Tracking**: Each cigarette logged = **₹300 penalty**
- **📊 Statistics**: Track your progress and total penalties
- **🤖 Telegram Integration**: All tracking happens via Telegram bot

## How It Works

1. **Daily Wake-up Check**:
   - Send a photo to the Telegram bot before 6:10 AM IST
   - If no photo by 6:10 AM, ₹50 is automatically deducted
   - Bot sends you a notification about the penalty

2. **Cigarette Tracking**:
   - Use `/cigarette` or `/smoke` command when you smoke
   - ₹300 penalty is immediately applied
   - Optional: Add a note like `/cigarette feeling stressed`

3. **Monitoring**:
   - Use `/status` to see today's summary
   - Use `/stats` to see last 30 days statistics
   - Access web API at `/api/habit/today` and `/api/habit/stats`

## Setup Instructions

### Step 1: Create a Telegram Bot

1. **Open Telegram** and search for `@BotFather`
2. **Send** `/newbot` command
3. **Choose a name** for your bot (e.g., "My Habit Tracker")
4. **Choose a username** (must end with 'bot', e.g., "my_habit_tracker_bot")
5. **Copy the token** that BotFather sends you (looks like: `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`)

### Step 2: Get Your Telegram User ID

1. **Open Telegram** and search for `@userinfobot`
2. **Send** `/start` command
3. **Copy your User ID** (a number like: `123456789`)

### Step 3: Configure Environment Variables

Create a `.env` file in the `backend` directory:

```bash
cd backend
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
TELEGRAM_USER_ID=123456789
DB_PATH=habit_tracker.db
```

**Important**: Never commit your `.env` file to git! It contains sensitive information.

### Step 4: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 5: Start the Server

```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The server will:
- Start the Telegram bot
- Schedule daily checks at 6:10 AM IST
- Expose API endpoints at http://localhost:8000

### Step 6: Test Your Bot

1. **Open Telegram** and search for your bot (the username you chose)
2. **Send** `/start` to begin
3. **Send** `/help` to see all commands
4. **Send a photo** to test wake-up photo logging
5. **Send** `/status` to see your current stats

## Telegram Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Initialize the bot and see welcome message |
| `/help` | Show help message with all commands |
| `/status` | Get today's summary (photo status, cigarettes, penalties) |
| `/stats` | Get last 30 days statistics |
| `/cigarette [note]` | Log a cigarette with optional note |
| `/smoke [note]` | Same as /cigarette |
| Send photo | Log wake-up photo |

## REST API Endpoints

### Get Today's Summary
```bash
GET /api/habit/today
```

**Response:**
```json
{
  "date": "2025-11-21",
  "wake_up_photo_uploaded": true,
  "cigarettes_count": 0,
  "total_penalty": 0
}
```

### Get Statistics
```bash
GET /api/habit/stats?days=30
```

**Response:**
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

### Manual Cigarette Logging
```bash
POST /api/habit/cigarette
Content-Type: application/json

{
  "note": "Optional note"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Cigarette logged successfully",
  "penalty": 300
}
```

## Database Schema

The system uses SQLite with the following tables:

- **wake_up_photos**: Stores daily wake-up photos
- **cigarette_logs**: Logs each cigarette with timestamp
- **penalties**: Records all financial penalties
- **daily_summary**: Aggregated daily statistics

Database file: `habit_tracker.db` (created automatically)

## Deployment

### Option 1: Local Server

Keep the server running on your local machine or Raspberry Pi:

```bash
cd backend
gunicorn main:app -w 1 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

**Note**: Use `-w 1` (single worker) to avoid issues with the scheduler running multiple times.

### Option 2: Cloud Deployment (Render, Heroku, etc.)

1. **Push to GitHub** (make sure `.env` is in `.gitignore`)
2. **Deploy to your platform** of choice
3. **Set environment variables** in the platform's dashboard:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_USER_ID`
4. The bot will start automatically when the server starts

### Important Notes for Deployment

- **Single Worker**: Use only 1 worker to prevent duplicate scheduled jobs
- **Persistent Storage**: Make sure the database persists between restarts
- **Environment Variables**: Set them in your deployment platform
- **Timezone**: The system uses IST (Asia/Kolkata) for all time checks

## Customization

### Change Penalty Amounts

Edit `backend/habit_tracker.py`:

```python
WAKE_UP_PENALTY = 50  # Change to your amount
CIGARETTE_PENALTY = 300  # Change to your amount
```

### Change Wake-up Deadline

Edit `backend/habit_tracker.py`:

```python
WAKE_UP_DEADLINE = time(6, 10, 0)  # Change to your time (HH, MM, SS)
```

### Change Timezone

Edit `backend/habit_tracker.py`:

```python
IST = pytz.timezone('Asia/Kolkata')  # Change to your timezone
```

## Troubleshooting

### Bot not responding

1. Check if the server is running
2. Verify `TELEGRAM_BOT_TOKEN` is correct
3. Check server logs for errors
4. Make sure your User ID matches `TELEGRAM_USER_ID`

### Penalties not being applied

1. Check server logs at 6:10 AM IST
2. Verify scheduler is running (check startup logs)
3. Test manually with `/status` command

### Database errors

1. Check if `habit_tracker.db` file exists and is writable
2. Delete the database file to reset (will lose all data)
3. Check disk space

### Photo uploads not working

1. Make sure you're sending actual photos (not files)
2. Check bot has permission to receive photos
3. Verify server logs for errors

## Privacy & Security

- **Bot is Private**: Only responds to your User ID
- **Data is Local**: All data stored in local SQLite database
- **No Cloud Storage**: Photos are not stored, only metadata
- **Secure Token**: Keep your bot token secret

## Tips for Success

1. **Set Phone Alarm**: Remind yourself to send photo by 6:10 AM
2. **Create Telegram Widget**: Add bot to home screen for quick access
3. **Daily Check**: Use `/status` every evening to track progress
4. **Weekly Review**: Use `/stats` to see trends and improve
5. **Be Honest**: The system only works if you're honest about cigarettes

## Support

For issues or questions:
1. Check the logs: `tail -f backend/logs.txt`
2. Test API endpoints: http://localhost:8000/docs
3. Verify Telegram bot: Send `/help` to your bot

## Example Daily Workflow

**Morning (6:00 AM)**:
- Wake up
- Take a selfie
- Send to Telegram bot
- Receive confirmation: "✅ Wake-up photo received at 6:02 AM! 🎉 No penalty today."

**During Day (if tempted to smoke)**:
- Send `/cigarette` to bot
- Receive penalty notice: "🚬 Cigarette logged. 💰 ₹300 penalty applied."
- Feel the financial impact, think twice next time

**Evening**:
- Send `/status` to review the day
- See your progress and penalties
- Plan to do better tomorrow

**Weekly**:
- Send `/stats` to see 30-day trends
- Celebrate successes (high wake-up rate, low cigarettes)
- Identify patterns and improve

---

**Good luck building better habits! 🎯**
