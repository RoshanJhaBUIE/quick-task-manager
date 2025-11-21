# Habit Tracker Telegram Bot

A Telegram bot that helps you build better habits by tracking wake-up times and cigarette consumption with automatic penalty deductions.

## Features

### ⏰ Wake-up Photo Tracking
- **Deadline**: Upload a photo between 6:00 AM - 6:10 AM IST daily
- **Penalty**: ₹50 deduction if you miss the deadline
- **Automatic Check**: Bot checks at 6:11 AM IST and deducts automatically if no photo was submitted

### 🚭 Cigarette Tracking
- **Report**: Use `/smoke` command to report when you smoke
- **Penalty**: ₹300 deduction per cigarette
- **Honesty**: Self-reporting system to track consumption

### 📊 Balance & History
- **Balance**: Check your total deductions with `/balance`
- **History**: View recent violations with `/history`
- **Database**: All data stored in SQLite database

## Setup Instructions

### 1. Create a Telegram Bot

1. Open Telegram and search for `@BotFather`
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the bot token (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the `backend` directory:

```bash
cp .env.example .env
```

Edit `.env` and add your bot token:

```
TELEGRAM_BOT_TOKEN=your_actual_bot_token_here
```

### 4. Run the Bot

```bash
python main.py
```

Or use python-dotenv to load environment variables:

```bash
python -m dotenv run python main.py
```

## Bot Commands

- `/start` - Show welcome message and rules
- `/help` - Display help guide
- `/balance` - Check your current balance (total deductions)
- `/history` - View last 10 violations
- `/smoke` - Report a cigarette (deducts ₹300)

## How It Works

### Wake-up Photo System
1. User uploads a photo between 6:00 AM - 6:10 AM IST
2. Bot records the photo submission for that day
3. At 6:11 AM IST, bot checks if photo was submitted
4. If no photo found, automatically deducts ₹50

### Cigarette Tracking
1. User sends `/smoke` command
2. Bot immediately deducts ₹300
3. Violation is recorded in database
4. User receives confirmation message

## Database Schema

The bot uses SQLite database (`habit_tracker.db`) with three tables:

- **users**: Stores user information and balance
- **violations**: Records all violations and deductions
- **wakeup_photos**: Tracks daily wake-up photo submissions

## Time Zone

All times are in **IST (Indian Standard Time)** - Asia/Kolkata timezone.

## Deployment

### Local Development
```bash
python main.py
```

### Production Deployment
For production, you can:
1. Use a process manager like `systemd` or `supervisord`
2. Deploy on a VPS or cloud server
3. Use Docker containerization
4. Set up as a background service

Example systemd service:
```ini
[Unit]
Description=Habit Tracker Telegram Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/backend
Environment="TELEGRAM_BOT_TOKEN=your_token"
ExecStart=/usr/bin/python3 main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## Notes

- The bot runs continuously and checks daily at 6:11 AM IST
- Make sure your server/system clock is synchronized correctly
- The bot must be running 24/7 for automatic daily checks
- All data is stored locally in SQLite database

## Troubleshooting

**Bot not responding:**
- Check if bot token is correct
- Verify bot is running and connected
- Check logs for errors

**Daily check not working:**
- Ensure bot is running 24/7
- Verify system timezone is correct
- Check scheduler logs

**Database errors:**
- Ensure write permissions in backend directory
- Check disk space availability
