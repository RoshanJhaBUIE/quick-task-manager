"""
Telegram Bot for Habit Tracking and Penalty System
- Wake-up photo check: Must upload photo by 6:10 AM IST, else ₹50 deduction
- Cigarette tracking: Report smoking, ₹300 deduction per cigarette
"""

import os
import sqlite3
import logging
from datetime import datetime, time, timedelta
from typing import Optional
from contextlib import contextmanager

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# IST timezone
IST = pytz.timezone('Asia/Kolkata')

# Database setup
DB_PATH = 'habit_tracker.db'

def init_database():
    """Initialize SQLite database with required tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            balance REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Violations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS violations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            violation_type TEXT,
            amount REAL,
            date DATE,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            notes TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')
    
    # Wake-up photos table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS wakeup_photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            photo_file_id TEXT,
            date DATE,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')
    
    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def get_or_create_user(user_id: int, username: Optional[str] = None):
    """Get user from database or create if doesn't exist"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        
        if not user:
            cursor.execute(
                'INSERT INTO users (user_id, username) VALUES (?, ?)',
                (user_id, username)
            )
            conn.commit()
            logger.info(f"Created new user: {user_id}")
            return {'user_id': user_id, 'username': username, 'balance': 0.0}
        
        return dict(user)

def update_balance(user_id: int, amount: float):
    """Update user balance"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE users SET balance = balance + ? WHERE user_id = ?',
            (amount, user_id)
        )
        conn.commit()

def record_violation(user_id: int, violation_type: str, amount: float, notes: str = ""):
    """Record a violation and update balance"""
    today = datetime.now(IST).date()
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO violations (user_id, violation_type, amount, date, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, violation_type, amount, today, notes))
        conn.commit()
    
    update_balance(user_id, -amount)  # Deduct from balance
    logger.info(f"Recorded violation: {user_id} - {violation_type} - ₹{amount}")

def record_wakeup_photo(user_id: int, photo_file_id: str):
    """Record wake-up photo submission"""
    today = datetime.now(IST).date()
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Check if already submitted today
        cursor.execute('''
            SELECT * FROM wakeup_photos 
            WHERE user_id = ? AND date = ?
        ''', (user_id, today))
        
        if cursor.fetchone():
            return False  # Already submitted today
        
        cursor.execute('''
            INSERT INTO wakeup_photos (user_id, photo_file_id, date)
            VALUES (?, ?, ?)
        ''', (user_id, photo_file_id, today))
        conn.commit()
    
    logger.info(f"Recorded wake-up photo: {user_id} - {today}")
    return True

def check_wakeup_photo_submitted(user_id: int, date: datetime.date) -> bool:
    """Check if wake-up photo was submitted on a given date"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM wakeup_photos 
            WHERE user_id = ? AND date = ?
        ''', (user_id, date))
        return cursor.fetchone() is not None

def get_user_balance(user_id: int) -> float:
    """Get current user balance"""
    user = get_or_create_user(user_id)
    return user.get('balance', 0.0)

def get_violations_history(user_id: int, limit: int = 10):
    """Get recent violations history"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM violations 
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (user_id, limit))
        return [dict(row) for row in cursor.fetchall()]

# Telegram Bot Handlers

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user = update.effective_user
    get_or_create_user(user.id, user.username)
    
    welcome_message = f"""
👋 Welcome to Habit Tracker Bot, {user.first_name}!

📋 **Rules:**
1. ⏰ **Wake-up Photo**: Upload a photo by 6:10 AM IST daily
   - Missing deadline = ₹50 deduction

2. 🚭 **Cigarette Tracking**: Report when you smoke
   - Each cigarette = ₹300 deduction

📊 **Commands:**
/start - Show this welcome message
/balance - Check your current balance
/history - View recent violations
/smoke - Report a cigarette
/help - Show help message

Let's build better habits together! 💪
    """
    await update.message.reply_text(welcome_message, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """
📖 **Help Guide**

**Daily Wake-up Check:**
- Upload a photo between 6:00 AM - 6:10 AM IST
- Photo must be sent directly to this bot
- Missing the deadline results in ₹50 deduction

**Cigarette Tracking:**
- Use /smoke command when you smoke
- Each report deducts ₹300
- Be honest! 🚭

**Other Commands:**
/balance - See your current balance (deductions)
/history - View last 10 violations
/stats - View statistics

**Time Zone:** All times are in IST (Indian Standard Time)
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /balance command"""
    user_id = update.effective_user.id
    balance = get_user_balance(user_id)
    
    message = f"""
💰 **Your Balance**

Total Deductions: ₹{abs(balance):.2f}

{'🎉 Great job! No deductions yet!' if balance == 0 else '💪 Keep working on your habits!'}
    """
    await update.message.reply_text(message, parse_mode='Markdown')

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /history command"""
    user_id = update.effective_user.id
    violations = get_violations_history(user_id, limit=10)
    
    if not violations:
        await update.message.reply_text("📝 No violations recorded yet. Keep it up! 🎉")
        return
    
    message = "📜 **Recent Violations**\n\n"
    for v in violations:
        date = datetime.fromisoformat(v['date']).strftime('%d %b %Y')
        message += f"• {date}: {v['violation_type']} - ₹{v['amount']:.2f}\n"
        if v['notes']:
            message += f"  _{v['notes']}_\n"
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def smoke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /smoke command - report cigarette"""
    user_id = update.effective_user.id
    get_or_create_user(user_id, update.effective_user.username)
    
    record_violation(user_id, "cigarette", 300.0, "Cigarette reported")
    
    balance = get_user_balance(user_id)
    message = f"""
🚭 **Cigarette Reported**

Deduction: ₹300.00
Current Balance: ₹{abs(balance):.2f}

Stay strong! 💪
    """
    await update.message.reply_text(message, parse_mode='Markdown')

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle photo messages - check if it's a wake-up photo"""
    user_id = update.effective_user.id
    get_or_create_user(user_id, update.effective_user.username)
    
    now = datetime.now(IST)
    current_time = now.time()
    wakeup_start = time(6, 0)  # 6:00 AM
    wakeup_deadline = time(6, 10)  # 6:10 AM
    
    # Check if photo is within wake-up window
    if wakeup_start <= current_time <= wakeup_deadline:
        photo = update.message.photo[-1]  # Get highest resolution
        success = record_wakeup_photo(user_id, photo.file_id)
        
        if success:
            message = f"""
✅ **Wake-up Photo Received!**

Time: {current_time.strftime('%I:%M %p')} IST
Date: {now.strftime('%d %b %Y')}

Great job waking up on time! 🌅
            """
            await update.message.reply_text(message, parse_mode='Markdown')
        else:
            await update.message.reply_text(
                "⚠️ You've already submitted a wake-up photo today!"
            )
    else:
        # Photo outside wake-up window
        await update.message.reply_text(
            f"""
⏰ **Wake-up Photo Window**

Current time: {current_time.strftime('%I:%M %p')} IST

Wake-up photos must be submitted between:
6:00 AM - 6:10 AM IST

This photo was not recorded as a wake-up photo.
            """,
            parse_mode='Markdown'
        )

async def check_daily_wakeup():
    """Scheduled task to check if wake-up photo was submitted"""
    logger.info("Running daily wake-up check...")
    
    now = datetime.now(IST)
    # Check at 6:11 AM IST (after deadline)
    if now.time() < time(6, 11):
        return
    
    today = now.date()
    
    # Get all users
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT user_id FROM users')
        users = cursor.fetchall()
    
    for user_row in users:
        user_id = user_row['user_id']
        
        # Check if photo was submitted today
        if not check_wakeup_photo_submitted(user_id, today):
            # Deduct ₹50 for missing wake-up photo
            record_violation(
                user_id,
                "missed_wakeup_photo",
                50.0,
                f"Did not submit wake-up photo by 6:10 AM on {today}"
            )
            
            # Notify user (if bot token is available)
            try:
                from telegram import Bot
                bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
                if bot_token:
                    bot = Bot(token=bot_token)
                    balance = get_user_balance(user_id)
                    await bot.send_message(
                        chat_id=user_id,
                        text=f"""
⚠️ **Wake-up Photo Missed**

You didn't submit a wake-up photo by 6:10 AM IST today.

Deduction: ₹50.00
Current Balance: ₹{abs(balance):.2f}

Set an alarm and don't forget tomorrow! ⏰
                        """,
                        parse_mode='Markdown'
                    )
            except Exception as e:
                logger.error(f"Error notifying user {user_id}: {e}")

def main():
    """Main function to start the bot"""
    # Initialize database
    init_database()
    
    # Get bot token from environment
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN environment variable not set!")
        logger.error("Please set it before running the bot.")
        return
    
    # Create application
    application = Application.builder().token(bot_token).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("balance", balance))
    application.add_handler(CommandHandler("history", history))
    application.add_handler(CommandHandler("smoke", smoke))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    
    # Set up scheduler for daily wake-up check
    scheduler = AsyncIOScheduler(timezone=IST)
    # Check every day at 6:11 AM IST
    scheduler.add_job(
        check_daily_wakeup,
        trigger=CronTrigger(hour=6, minute=11, timezone=IST),
        id='daily_wakeup_check',
        replace_existing=True
    )
    scheduler.start()
    logger.info("Scheduler started - checking daily at 6:11 AM IST")
    
    # Start the bot
    logger.info("Starting Telegram bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
