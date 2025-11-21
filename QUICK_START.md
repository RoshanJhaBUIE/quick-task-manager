# Quick Start Guide - Habit Accountability Tracker

## 🚀 Get Started in 5 Minutes

### 1️⃣ Create Your Telegram Bot

Open Telegram and talk to **@BotFather**:

```
You: /newbot
BotFather: Alright, a new bot. How are we going to call it?
You: My Habit Tracker
BotFather: Good. Now choose a username for your bot.
You: my_habit_tracker_bot
BotFather: Done! Keep your token safe: 123456:ABC-DEF...
```

**Copy the token!** ✅

### 2️⃣ Get Your User ID

Open Telegram and talk to **@userinfobot**:

```
You: /start
Bot: Your user id: 123456789
```

**Copy your ID!** ✅

### 3️⃣ Configure the App

```bash
cd backend
cp .env.example .env
nano .env  # or use any text editor
```

Add your credentials:
```env
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
TELEGRAM_USER_ID=123456789
```

Save and close! ✅

### 4️⃣ Run the App

Easy mode (using start script):
```bash
./start.sh
```

Manual mode:
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

You should see:
```
Starting Habit Tracker Bot...
Bot started successfully!
...
Application startup complete.
```

✅ Server running!

### 5️⃣ Test Your Bot

Open Telegram and find your bot (search for the username you created).

Send: `/start`

You should get:
```
🎯 Welcome to Habit Accountability Tracker!

This bot helps you stay accountable with financial penalties:
• 📸 Upload wake-up photo by 6:10 AM IST → Avoid ₹50 penalty
• 🚬 Log cigarettes → ₹300 penalty each
...
```

✅ Bot working!

### 6️⃣ Try It Out

**Send a photo** (any photo to test):
```
✅ Wake-up photo received at 2:34 PM!
📸 Photo received...
```

**Check status**:
```
/status
```

**Check stats**:
```
/stats
```

**Log a cigarette** (if applicable):
```
/cigarette feeling stressed
```

---

## 📱 Daily Usage

### Every Morning (before 6:10 AM IST)
1. Wake up
2. Take a selfie
3. Send to bot
4. Avoid ₹50 penalty! 🎉

### When Tempted to Smoke
1. If you smoke, be honest
2. Send `/cigarette` to bot
3. ₹300 penalty applied
4. Track your progress

### Check Progress
- `/status` - See today
- `/stats` - See last 30 days

---

## 🌐 Web Interface

While the bot is running, visit:

- **API Docs**: http://localhost:8000/docs
- **Today's Summary**: http://localhost:8000/api/habit/today
- **Statistics**: http://localhost:8000/api/habit/stats

---

## ⚙️ Customization

Want to change penalties or times? Edit `backend/habit_tracker.py`:

```python
WAKE_UP_PENALTY = 50      # Change to your amount
CIGARETTE_PENALTY = 300   # Change to your amount
WAKE_UP_DEADLINE = time(6, 10, 0)  # Change time (HH, MM, SS)
```

Restart the server after changes.

---

## 🆘 Troubleshooting

**Bot not responding?**
- Check server is running
- Verify bot token is correct
- Make sure User ID is correct

**Penalties not working?**
- Server must be running 24/7
- Check timezone is set to IST
- Look at server logs

**Need to reset everything?**
```bash
rm backend/habit_tracker.db  # Deletes all data!
```

---

## 📚 Full Documentation

See [HABIT_TRACKER_SETUP.md](HABIT_TRACKER_SETUP.md) for:
- Detailed setup instructions
- API documentation
- Deployment options
- Customization guide
- Troubleshooting

---

## 🎯 Tips for Success

1. **Phone alarm at 6:00 AM** - Don't forget the photo!
2. **Keep bot easily accessible** - Add to favorites
3. **Be honest** - Only works if you track truthfully
4. **Review weekly** - Use `/stats` to see progress
5. **Celebrate wins** - Every day without penalties is a victory!

---

**Ready to build better habits? Let's go! 💪**
