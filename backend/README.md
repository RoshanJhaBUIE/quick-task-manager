# Habit Tracking Telegram Bot

A Telegram bot that helps you build better habits through automatic penalty deductions.

## Features

### 📸 Wake-Up Photo Tracking
- Upload a photo between **6:00 AM - 6:10 AM IST** every day
- If you miss the window, **₹50 is automatically deducted** at 6:11 AM
- Get instant confirmation when you upload on time

### 🚭 Cigarette Tracking
- Use `/smoke` command to record when you smoke
- Each cigarette = **₹300 deduction**
- Track your smoking habits and total penalties

### 📊 Statistics & History
- View your total deductions with `/status`
- Check detailed history with `/history`
- See your wake-up photo success rate
- Track cigarette count and penalties

## Setup Instructions

### 1. Create a Telegram Bot

1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the bot token you receive

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Set Environment Variable

```bash
export TELEGRAM_BOT_TOKEN='your_bot_token_here'
```

Or create a `.env` file:
```
TELEGRAM_BOT_TOKEN=your_bot_token_here
```

### 4. Run the Bot

```bash
python main.py
```

## Bot Commands

- `/start` - Welcome message and instructions
- `/help` - Detailed help information
- `/status` - Check your current deductions and stats
- `/smoke` - Record a cigarette (₹300 deduction)
- `/history` - View your deduction history

## How It Works

### Wake-Up Photo System

1. **Time Window**: 6:00 AM - 6:10 AM IST
2. **Upload**: Send any photo during this window
3. **Verification**: Bot confirms if uploaded on time
4. **Penalty**: If missed, ₹50 deducted at 6:11 AM automatically

### Cigarette Tracking

1. **Command**: Use `/smoke` whenever you smoke
2. **Recording**: Bot records timestamp and date
3. **Deduction**: ₹300 automatically added to your total
4. **Tracking**: View total cigarettes and penalties in `/status`

## Data Storage

User data is stored in `user_data.json` file with the following structure:

```json
{
  "user_id": {
    "total_deductions": 0,
    "wake_up_photos": [],
    "missed_wake_ups": [],
    "cigarette_events": [],
    "deductions": [],
    "created_at": "timestamp"
  }
}
```

## Timezone

All times are in **IST (Indian Standard Time)** - Asia/Kolkata timezone.

## Deployment

### Local Development
```bash
python main.py
```

### Production (with systemd)
Create a service file to keep the bot running 24/7:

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

[Install]
WantedBy=multi-user.target
```

## Notes

- The bot runs a scheduled task every minute to check for missed wake-ups
- Wake-up check runs at 6:11 AM IST daily
- All data is stored locally in JSON format
- Make sure your server timezone is correctly set

## Troubleshooting

1. **Bot not responding**: Check if `TELEGRAM_BOT_TOKEN` is set correctly
2. **Time issues**: Ensure server timezone is set to IST
3. **Data not saving**: Check file permissions for `user_data.json`

## License

MIT License - Feel free to modify and use for your personal habit tracking!
