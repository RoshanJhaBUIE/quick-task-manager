# System Flow Diagram

## Daily Wake-up Photo Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    MORNING ROUTINE                          │
└─────────────────────────────────────────────────────────────┘

Time: 6:00 AM - 6:10 AM IST
┌──────────────┐
│  You wake up │
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│  Take selfie     │
└──────┬───────────┘
       │
       ▼
┌────────────────────────┐       ┌──────────────────────┐
│ Send photo to Telegram │──────▶│  Telegram Bot        │
│        Bot             │       │  Receives photo      │
└────────────────────────┘       └──────┬───────────────┘
                                        │
                                        ▼
                                 ┌──────────────────────┐
                                 │  habit_tracker.py    │
                                 │  logs photo upload   │
                                 └──────┬───────────────┘
                                        │
                                        ▼
                                 ┌──────────────────────┐
                                 │  SQLite Database     │
                                 │  wake_up_photos      │
                                 └──────┬───────────────┘
                                        │
                                        ▼
                                 ┌──────────────────────┐
                                 │  Confirmation sent   │
                                 │  "✅ Photo logged!"  │
                                 └──────────────────────┘


Time: Exactly 6:10 AM IST
┌──────────────────────────────────────┐
│  APScheduler triggers daily check    │
└──────┬───────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────┐
│  Check: Photo uploaded today?        │
└──────┬───────────────────────────────┘
       │
       ├─── YES ───▶ ┌──────────────────────┐
       │             │  No penalty          │
       │             │  Log success         │
       │             └──────────────────────┘
       │
       └─── NO ────▶ ┌──────────────────────┐
                     │  Apply ₹50 penalty   │
                     │  Log in database     │
                     └──────┬───────────────┘
                            │
                            ▼
                     ┌──────────────────────┐
                     │  Send notification   │
                     │  to Telegram         │
                     │  "⚠️ ₹50 penalty!"   │
                     └──────────────────────┘
```

## Cigarette Tracking Flow

```
┌─────────────────────────────────────────────────────────────┐
│                  CIGARETTE LOGGING                          │
└─────────────────────────────────────────────────────────────┘

Anytime during the day
┌──────────────────┐
│  You smoke       │
│  (be honest!)    │
└──────┬───────────┘
       │
       ▼
┌────────────────────────┐       ┌──────────────────────┐
│ Send /cigarette or     │──────▶│  Telegram Bot        │
│ /smoke command         │       │  receives command    │
└────────────────────────┘       └──────┬───────────────┘
                                        │
                                        ▼
                                 ┌──────────────────────┐
                                 │  habit_tracker.py    │
                                 │  log_cigarette()     │
                                 └──────┬───────────────┘
                                        │
                                        ├──▶ Log to cigarette_logs
                                        ├──▶ Add ₹300 to penalties
                                        └──▶ Update daily_summary
                                        │
                                        ▼
                                 ┌──────────────────────┐
                                 │  Response sent       │
                                 │  "🚬 ₹300 penalty"   │
                                 └──────────────────────┘
```

## Status Check Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    STATUS CHECK                             │
└─────────────────────────────────────────────────────────────┘

┌────────────────────┐       ┌──────────────────────┐
│  You send          │──────▶│  Telegram Bot        │
│  /status           │       │  receives command    │
└────────────────────┘       └──────┬───────────────┘
                                    │
                                    ▼
                             ┌──────────────────────┐
                             │  habit_tracker.py    │
                             │  get_today_summary() │
                             └──────┬───────────────┘
                                    │
                                    ▼
                             ┌──────────────────────┐
                             │  Query Database      │
                             │  daily_summary       │
                             └──────┬───────────────┘
                                    │
                                    ▼
                             ┌──────────────────────┐
                             │  Format response:    │
                             │  📸 Photo: ✅/❌      │
                             │  🚬 Cigarettes: N    │
                             │  💰 Penalty: ₹X      │
                             └──────┬───────────────┘
                                    │
                                    ▼
                             ┌──────────────────────┐
                             │  Send to Telegram    │
                             └──────────────────────┘
```

## Database Structure

```
┌──────────────────────────────────────────────────────────────┐
│                    SQLite Database                           │
│                  habit_tracker.db                            │
└──────────────────────────────────────────────────────────────┘

┌───────────────────────┐
│  wake_up_photos       │
├───────────────────────┤
│ • id (PRIMARY KEY)    │
│ • date (UNIQUE)       │
│ • upload_time         │
│ • file_id             │
│ • uploaded (BOOL)     │
│ • created_at          │
└───────────────────────┘
         │
         │ Referenced by daily_summary
         ▼
┌───────────────────────┐
│  daily_summary        │
├───────────────────────┤
│ • id (PRIMARY KEY)    │
│ • date (UNIQUE)       │
│ • wake_up_uploaded    │
│ • cigarettes_count    │
│ • total_penalty       │
│ • created_at          │
└───────────────────────┘
         ▲
         │ Updated by cigarette_logs & penalties
         │
┌────────┴──────────────┐
│                       │
┌───────────────────────┐   ┌───────────────────────┐
│  cigarette_logs       │   │  penalties            │
├───────────────────────┤   ├───────────────────────┤
│ • id (PRIMARY KEY)    │   │ • id (PRIMARY KEY)    │
│ • date                │   │ • date                │
│ • time                │   │ • penalty_type        │
│ • note                │   │ • amount              │
│ • created_at          │   │ • reason              │
└───────────────────────┘   │ • created_at          │
                            └───────────────────────┘
```

## REST API Flow

```
┌──────────────────────────────────────────────────────────────┐
│                  WEB API ACCESS                              │
└──────────────────────────────────────────────────────────────┘

Browser/App                      FastAPI Server
    │                                  │
    │  GET /api/habit/today           │
    ├─────────────────────────────────▶│
    │                                  │
    │                                  ├─▶ get_today_summary()
    │                                  │
    │                                  ├─▶ Query database
    │                                  │
    │  ◀─────────────────────────────┤
    │  {                               │
    │    "date": "2025-11-21",        │
    │    "wake_up_uploaded": true,    │
    │    "cigarettes": 0,             │
    │    "penalty": 0                 │
    │  }                               │
    │                                  │
    │  GET /api/habit/stats?days=30   │
    ├─────────────────────────────────▶│
    │                                  │
    │                                  ├─▶ get_statistics(30)
    │                                  │
    │                                  ├─▶ Query database
    │                                  │   (30 days of data)
    │                                  │
    │  ◀─────────────────────────────┤
    │  {                               │
    │    "total_penalty": 450,        │
    │    "success_rate": 90%,         │
    │    "cigarettes": 5,             │
    │    ...                          │
    │  }                               │
```

## Server Startup Flow

```
┌──────────────────────────────────────────────────────────────┐
│                  SERVER STARTUP                              │
└──────────────────────────────────────────────────────────────┘

./start.sh or uvicorn main:app
         │
         ▼
┌─────────────────────────┐
│  Load environment vars  │
│  from .env              │
└─────────┬───────────────┘
          │
          ▼
┌─────────────────────────┐
│  Initialize FastAPI     │
│  app with lifespan      │
└─────────┬───────────────┘
          │
          ▼
┌─────────────────────────┐
│  Initialize database    │
│  (create tables)        │
└─────────┬───────────────┘
          │
          ▼
┌─────────────────────────┐
│  Start Telegram bot     │
│  - Connect to API       │
│  - Register handlers    │
└─────────┬───────────────┘
          │
          ▼
┌─────────────────────────┐
│  Start APScheduler      │
│  - Schedule 6:10 AM job │
└─────────┬───────────────┘
          │
          ▼
┌─────────────────────────┐
│  Server ready!          │
│  - Bot listening        │
│  - API endpoints live   │
│  - Scheduler running    │
└─────────────────────────┘
```

## Data Flow Summary

```
You (Telegram)
      │
      │ Photos, Commands
      ▼
Telegram Bot (python-telegram-bot)
      │
      │ Events, Messages
      ▼
Habit Tracker Module (habit_tracker.py)
      │
      ├──▶ Database Operations (SQLite)
      │
      ├──▶ Scheduler (APScheduler)
      │
      └──▶ REST API (FastAPI)
            │
            ▼
      Web Dashboard/Apps
```

## Key Components Interaction

```
┌─────────────────────────────────────────────────────────────────┐
│                     SYSTEM COMPONENTS                           │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐
│   Telegram Bot   │ ◀──── Bot Token (from .env)
│   (24/7 Active)  │ ◀──── User ID (from .env)
└────────┬─────────┘
         │
         │ Communicates via
         │ python-telegram-bot
         ▼
┌──────────────────┐
│  FastAPI Server  │
│  (main.py)       │
└────────┬─────────┘
         │
         │ Imports & Uses
         ▼
┌──────────────────┐       Uses        ┌──────────────────┐
│ habit_tracker.py │◀─────────────────▶│   SQLite DB      │
│                  │                    │ (habit_tracker.db)│
│ • HabitDatabase  │                    └──────────────────┘
│ • HabitBot       │
│ • Scheduler      │
└────────┬─────────┘
         │
         │ Schedules
         ▼
┌──────────────────┐
│  APScheduler     │
│  Cron: 6:10 AM   │
│  Timezone: IST   │
└──────────────────┘
```

## Timeline Example: A Day in the Life

```
Time          Event                                 Action
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
00:00 AM      New day starts                        Reset daily tracking
06:00 AM      You wake up                           -
06:05 AM      You send photo to bot                 ✅ Logged in database
06:10 AM      Scheduler runs                        ✓ Photo found, no penalty
09:30 AM      You send /status                      📊 Shows 0 penalties
02:15 PM      Stress cigarette, send /cigarette     ⚠️ ₹300 penalty applied
05:45 PM      You send /status                      📊 Shows 1 cigarette, ₹300
08:00 PM      You send /stats                       📈 Shows 30-day trends
11:59 PM      Day ends                              💾 Daily summary saved
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Total for day: 1 cigarette, ₹300 penalty, wake-up ✅
```

## Success Path vs Failure Path

```
┌─────────────────────────────────────────────────────────────┐
│                    SUCCESS PATH                             │
└─────────────────────────────────────────────────────────────┘

6:05 AM → Send photo → Logged ✅
6:10 AM → Check runs → Photo found → No penalty 🎉
All day → No cigarettes → No penalties 🎉
Result: ₹0 penalty, Perfect day! 💯


┌─────────────────────────────────────────────────────────────┐
│                    FAILURE PATH                             │
└─────────────────────────────────────────────────────────────┘

6:10 AM → Check runs → No photo found → ₹50 penalty ⚠️
         → Notification sent
10:00 AM → Cigarette #1 → /cigarette → ₹300 ⚠️
3:00 PM → Cigarette #2 → /cigarette → ₹300 ⚠️
Result: ₹650 penalty total 😬
```

---

**This visual guide should help you understand how all the pieces work together!**
