# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Create Your Telegram Bot

1. Open Telegram
2. Search for **@BotFather**
3. Send `/newbot`
4. Follow the prompts to name your bot
5. **Copy the token** you receive (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Step 2: Setup the Bot

```bash
cd backend
chmod +x setup.sh
./setup.sh
```

Or manually:
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your token
```

### Step 3: Run the Bot

```bash
cd backend
python main.py
```

You should see: `Starting Telegram bot...`

## 📱 First Steps with Your Bot

1. **Find your bot** on Telegram (search for the name you gave it)
2. **Start a chat** and send `/start`
3. **Test it:**
   - Send `/status` to see your stats
   - Try `/smoke` to test cigarette tracking
   - Upload a photo between 6:00-6:10 AM IST to test wake-up tracking

## ⚙️ Configuration

### Set Your Bot Token

**Option 1: Environment Variable**
```bash
export TELEGRAM_BOT_TOKEN='your_token_here'
python main.py
```

**Option 2: .env File (Recommended)**
```bash
cd backend
echo "TELEGRAM_BOT_TOKEN=your_token_here" > .env
python main.py
```

## 🎯 How to Use

### Daily Wake-Up Routine

1. Set alarm for 6:00 AM IST
2. Wake up and take a photo (anything - yourself, your room, etc.)
3. Send photo to bot **between 6:00-6:10 AM IST**
4. Get confirmation ✅
5. If you miss it, ₹50 deducted automatically at 6:11 AM

### When You Smoke

1. Open chat with bot
2. Send `/smoke` command
3. ₹300 automatically deducted
4. Track in `/status`

### Check Your Progress

- `/status` - See total deductions and today's status
- `/history` - View last 10 deductions
- `/help` - Get help anytime

## 🔧 Keep Bot Running 24/7

The bot needs to run continuously to check for missed wake-ups.

**Option 1: Screen (Simple)**
```bash
screen -S habit-bot
cd backend
python main.py
# Press Ctrl+A then D to detach
# Reattach: screen -r habit-bot
```

**Option 2: systemd (Linux)**
```bash
sudo nano /etc/systemd/system/habit-bot.service
# Paste service configuration from README.md
sudo systemctl enable habit-bot
sudo systemctl start habit-bot
```

**Option 3: PM2 (Node.js process manager)**
```bash
npm install -g pm2
pm2 start "python backend/main.py" --name habit-bot
pm2 save
pm2 startup
```

## ❓ Troubleshooting

**Bot not responding?**
- Check token is correct in `.env`
- Make sure bot is running (`python main.py`)
- Check internet connection

**Missed wake-up not detected?**
- Bot must be running at 6:11 AM IST
- Check logs for errors
- Verify timezone is correct

**Time issues?**
- All times are in IST (Indian Standard Time)
- Bot automatically handles timezone conversion

## 📞 Need Help?

- Check `/help` command in bot
- Read full README.md
- Check backend/README.md for technical details

---

**Ready to build better habits! 💪**
