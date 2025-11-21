# Habit Accountability Tracker - Backend

## Files Overview

| File | Purpose |
|------|---------|
| `main.py` | FastAPI application with REST endpoints |
| `habit_tracker.py` | Core habit tracking logic, Telegram bot, database |
| `test_habit_tracker.py` | Test script to verify functionality |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for environment variables |
| `.env` | Your actual credentials (not in git) |

## Quick Test

```bash
# Test the database and logic
python test_habit_tracker.py

# Start the server
python -m uvicorn main:app --reload
```

## Environment Variables Required

```env
TELEGRAM_BOT_TOKEN=your_token_from_botfather
TELEGRAM_USER_ID=your_user_id_from_userinfobot
DB_PATH=habit_tracker.db
```

## API Endpoints

- `GET /` - Health check
- `GET /api/habit/today` - Today's summary
- `GET /api/habit/stats?days=30` - Statistics
- `POST /api/habit/cigarette` - Log cigarette

## Database Tables

1. **wake_up_photos** - Daily photo uploads
2. **cigarette_logs** - Each cigarette logged
3. **penalties** - All penalties applied
4. **daily_summary** - Daily aggregated stats

## Customization

Edit constants in `habit_tracker.py`:

```python
WAKE_UP_PENALTY = 50          # Rupees
CIGARETTE_PENALTY = 300       # Rupees
WAKE_UP_DEADLINE = time(6, 10, 0)  # HH:MM:SS
IST = pytz.timezone('Asia/Kolkata')
```

## Important Notes

1. **Single Worker**: Use `-w 1` with gunicorn to avoid duplicate schedulers
2. **24/7 Running**: Server must run continuously for daily checks
3. **Timezone**: All times are in IST (Asia/Kolkata)
4. **Private Bot**: Only responds to specified TELEGRAM_USER_ID
