# Habit Tracking Telegram Bot

A Telegram bot automation system that helps you build better habits through automatic penalty deductions.

## 🎯 Features

### 📸 Wake-Up Photo Tracking
- **Rule**: Upload a photo between **6:00 AM - 6:10 AM IST** every day
- **Penalty**: If you miss the window, **₹50 is automatically deducted** at 6:11 AM
- **Confirmation**: Get instant feedback when you upload on time

### 🚭 Cigarette Tracking
- **Command**: Use `/smoke` to record when you smoke
- **Penalty**: Each cigarette = **₹300 deduction**
- **Tracking**: Monitor your smoking habits and total penalties

### 📊 Statistics & History
- View total deductions with `/status`
- Check detailed history with `/history`
- Track wake-up photo success rate
- Monitor cigarette count and penalties

## 🚀 Quick Start

### 1. Create Your Telegram Bot

1. Open Telegram and message [@BotFather](https://t.me/botfather)
2. Send `/newbot` command
3. Follow instructions to name your bot
4. **Copy the bot token** you receive

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Set Your Bot Token

**Option A: Environment Variable**
```bash
export TELEGRAM_BOT_TOKEN='your_bot_token_here'
```

**Option B: Create `.env` file**
```bash
cd backend
cp .env.example .env
# Edit .env and add your token
```

### 4. Run the Bot

```bash
cd backend
python main.py
```

## 📱 Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message and instructions |
| `/help` | Detailed help information |
| `/status` | Check current deductions and stats |
| `/smoke` | Record a cigarette (₹300 deduction) |
| `/history` | View deduction history (last 10) |

## ⏰ How It Works

### Wake-Up Photo System

1. **Time Window**: Every day from 6:00 AM to 6:10 AM IST
2. **Upload**: Send any photo during this window
3. **Verification**: Bot confirms if uploaded on time
4. **Automatic Check**: At 6:11 AM IST, bot checks if you uploaded
5. **Penalty**: If missed, ₹50 is automatically deducted

### Cigarette Tracking

1. **Command**: Use `/smoke` whenever you smoke
2. **Recording**: Bot records timestamp and date
3. **Deduction**: ₹300 automatically added to your total
4. **History**: View all cigarettes in `/history`

## 💾 Data Storage

User data is stored locally in `backend/user_data.json`:

```json
{
  "user_id": {
    "total_deductions": 350,
    "wake_up_photos": [...],
    "missed_wake_ups": [...],
    "cigarette_events": [...],
    "deductions": [...]
  }
}
```

## 🌍 Timezone

All times are in **IST (Indian Standard Time)** - Asia/Kolkata timezone.

The bot automatically:
- Converts all timestamps to IST
- Checks wake-up window in IST
- Sends notifications in IST time format

## 🔧 Deployment

### Local Development
```bash
python backend/main.py
```

### Production (24/7 Running)

**Using systemd (Linux):**

1. Create service file: `/etc/systemd/system/habit-bot.service`
```ini
[Unit]
Description=Habit Tracking Telegram Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/backend
Environment="TELEGRAM_BOT_TOKEN=your_token"
ExecStart=/usr/bin/python3 main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

2. Enable and start:
```bash
sudo systemctl enable habit-bot
sudo systemctl start habit-bot
sudo systemctl status habit-bot
```

**Using Docker:**

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["python", "main.py"]
```

## 📋 Requirements

- Python 3.11+
- Telegram Bot Token (from @BotFather)
- Internet connection for Telegram API

## 🐛 Troubleshooting

**Bot not responding?**
- Check if `TELEGRAM_BOT_TOKEN` environment variable is set
- Verify token is correct (no extra spaces)
- Check internet connection

**Time issues?**
- Ensure server/system timezone is correct
- Bot uses IST timezone internally

**Data not saving?**
- Check file permissions for `user_data.json`
- Ensure write permissions in backend directory

**Missed wake-up not detected?**
- Bot checks at 6:11 AM IST every day
- Make sure bot is running 24/7
- Check logs for any errors

## 📝 Example Usage

1. **Morning routine:**
   - Wake up at 6:00 AM
   - Take a photo (yourself, your room, anything)
   - Send to bot between 6:00-6:10 AM
   - Get confirmation ✅

2. **If you smoke:**
   - Send `/smoke` command
   - Bot records it immediately
   - ₹300 added to deductions

3. **Check status:**
   - Use `/status` anytime
   - See total deductions
   - View today's progress

## 🔒 Privacy

- All data stored locally on your server
- No data sent to third parties
- Only you have access to your data
- Telegram handles all communication securely

## 📄 License

MIT License - Free to use and modify for personal habit tracking!

---

**Stay accountable and build better habits! 💪**
