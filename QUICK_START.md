# Quick Start Guide - Habit Tracker Telegram Bot

## 🚀 Get Started in 5 Minutes

### Step 1: Create Your Telegram Bot

1. Open Telegram app
2. Search for `@BotFather`
3. Send `/newbot`
4. Follow the prompts:
   - Choose a name for your bot
   - Choose a username (must end with 'bot')
5. Copy the bot token (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Step 2: Setup the Bot

```bash
cd backend
./setup.sh
```

Or manually:

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your TELEGRAM_BOT_TOKEN
```

### Step 3: Configure Bot Token

Edit `backend/.env`:

```
TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
```

### Step 4: Start the Bot

```bash
cd backend
python main.py
```

You should see:
```
INFO - Database initialized successfully
INFO - Scheduler started - checking daily at 6:11 AM IST
INFO - Starting Telegram bot...
```

### Step 5: Test the Bot

1. Open Telegram
2. Search for your bot (by the username you created)
3. Send `/start` command
4. You should receive a welcome message!

## 📱 How to Use

### Daily Wake-up Check
- **Between 6:00 AM - 6:10 AM IST**: Upload any photo to the bot
- **After 6:10 AM**: Bot will check and deduct ₹50 if no photo was uploaded

### Report Cigarette
- Send `/smoke` command anytime
- ₹300 will be deducted immediately

### Check Balance
- Send `/balance` to see total deductions

### View History
- Send `/history` to see recent violations

## ⚙️ Important Notes

1. **24/7 Operation**: The bot must run continuously for daily checks to work
2. **Time Zone**: All times are in IST (Indian Standard Time)
3. **Database**: Data is stored in `habit_tracker.db` in the backend folder
4. **Automatic Deductions**: Bot checks at 6:11 AM IST daily

## 🔧 Troubleshooting

**Bot not responding?**
- Check if bot token is correct in `.env`
- Verify bot is running (check terminal output)
- Make sure you've started a conversation with `/start`

**Daily check not working?**
- Bot must be running 24/7
- Check system timezone is correct
- Verify scheduler is running (check logs)

**Need help?**
- Check `backend/README.md` for detailed documentation
- Review logs in terminal for error messages

## 🎯 Example Usage

```
You: /start
Bot: 👋 Welcome to Habit Tracker Bot...

You: [Uploads photo at 6:05 AM IST]
Bot: ✅ Wake-up Photo Received! Great job waking up on time!

You: /smoke
Bot: 🚭 Cigarette Reported - Deduction: ₹300.00

You: /balance
Bot: 💰 Your Balance - Total Deductions: ₹300.00

You: /history
Bot: 📜 Recent Violations...
```

## 🚀 Production Deployment

For production, you'll want to:
1. Run the bot as a background service
2. Use a VPS or cloud server
3. Set up automatic restarts
4. Monitor logs

See `backend/README.md` for deployment options.
