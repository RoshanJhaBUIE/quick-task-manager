"""
Habit Accountability Tracker with Telegram Integration
Tracks wake-up photos and smoking penalties with automatic financial deductions
"""

import os
import sqlite3
from datetime import datetime, time, timedelta
from typing import Optional, List, Dict
import asyncio
import pytz
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import logging

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Constants
WAKE_UP_PENALTY = 50  # Rupees
CIGARETTE_PENALTY = 300  # Rupees
WAKE_UP_DEADLINE = time(6, 10, 0)  # 6:10 AM IST
IST = pytz.timezone('Asia/Kolkata')

# Database setup
DB_PATH = os.getenv('DB_PATH', 'habit_tracker.db')

class HabitDatabase:
    """Database manager for habit tracking"""
    
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database schema"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Wake-up photos table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS wake_up_photos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL UNIQUE,
                    upload_time TIMESTAMP NOT NULL,
                    file_id TEXT,
                    uploaded BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Cigarette logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cigarette_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL,
                    time TIMESTAMP NOT NULL,
                    note TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Penalties table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS penalties (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL,
                    penalty_type TEXT NOT NULL,
                    amount INTEGER NOT NULL,
                    reason TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Daily summary table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS daily_summary (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL UNIQUE,
                    wake_up_photo_uploaded BOOLEAN DEFAULT FALSE,
                    cigarettes_count INTEGER DEFAULT 0,
                    total_penalty INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            logger.info("Database initialized successfully")
    
    def log_wake_up_photo(self, upload_time: datetime, file_id: str = None) -> bool:
        """Log a wake-up photo upload"""
        date = upload_time.astimezone(IST).date()
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    INSERT INTO wake_up_photos (date, upload_time, file_id)
                    VALUES (?, ?, ?)
                    ON CONFLICT(date) DO UPDATE SET
                        upload_time = excluded.upload_time,
                        file_id = excluded.file_id,
                        uploaded = TRUE
                """, (date, upload_time, file_id))
                
                # Update daily summary
                cursor.execute("""
                    INSERT INTO daily_summary (date, wake_up_photo_uploaded)
                    VALUES (?, TRUE)
                    ON CONFLICT(date) DO UPDATE SET
                        wake_up_photo_uploaded = TRUE
                """, (date,))
                
                conn.commit()
                logger.info(f"Wake-up photo logged for {date}")
                return True
            except Exception as e:
                logger.error(f"Error logging wake-up photo: {e}")
                return False
    
    def log_cigarette(self, note: str = None) -> bool:
        """Log a cigarette and apply penalty"""
        now = datetime.now(IST)
        date = now.date()
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                # Log cigarette
                cursor.execute("""
                    INSERT INTO cigarette_logs (date, time, note)
                    VALUES (?, ?, ?)
                """, (date, now, note))
                
                # Add penalty
                cursor.execute("""
                    INSERT INTO penalties (date, penalty_type, amount, reason)
                    VALUES (?, 'cigarette', ?, 'Smoked a cigarette')
                """, (date, CIGARETTE_PENALTY))
                
                # Update daily summary
                cursor.execute("""
                    INSERT INTO daily_summary (date, cigarettes_count, total_penalty)
                    VALUES (?, 1, ?)
                    ON CONFLICT(date) DO UPDATE SET
                        cigarettes_count = cigarettes_count + 1,
                        total_penalty = total_penalty + ?
                """, (date, CIGARETTE_PENALTY, CIGARETTE_PENALTY))
                
                conn.commit()
                logger.info(f"Cigarette logged for {date}, penalty: {CIGARETTE_PENALTY}")
                return True
            except Exception as e:
                logger.error(f"Error logging cigarette: {e}")
                return False
    
    def apply_wake_up_penalty(self, date) -> bool:
        """Apply penalty for missing wake-up photo"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                # Check if photo was uploaded
                cursor.execute("""
                    SELECT uploaded FROM wake_up_photos WHERE date = ?
                """, (date,))
                result = cursor.fetchone()
                
                if result and result[0]:
                    logger.info(f"Wake-up photo found for {date}, no penalty")
                    return False
                
                # Add penalty
                cursor.execute("""
                    INSERT INTO penalties (date, penalty_type, amount, reason)
                    VALUES (?, 'wake_up', ?, 'No wake-up photo by 6:10 AM')
                """, (date, WAKE_UP_PENALTY))
                
                # Update daily summary
                cursor.execute("""
                    INSERT INTO daily_summary (date, total_penalty)
                    VALUES (?, ?)
                    ON CONFLICT(date) DO UPDATE SET
                        total_penalty = total_penalty + ?
                """, (date, WAKE_UP_PENALTY, WAKE_UP_PENALTY))
                
                conn.commit()
                logger.info(f"Wake-up penalty applied for {date}: {WAKE_UP_PENALTY}")
                return True
            except Exception as e:
                logger.error(f"Error applying wake-up penalty: {e}")
                return False
    
    def get_today_summary(self) -> Dict:
        """Get today's summary"""
        today = datetime.now(IST).date()
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get daily summary
            cursor.execute("""
                SELECT wake_up_photo_uploaded, cigarettes_count, total_penalty
                FROM daily_summary WHERE date = ?
            """, (today,))
            result = cursor.fetchone()
            
            if result:
                wake_up_uploaded, cigarettes, penalty = result
            else:
                wake_up_uploaded, cigarettes, penalty = False, 0, 0
            
            return {
                'date': str(today),
                'wake_up_photo_uploaded': wake_up_uploaded,
                'cigarettes_count': cigarettes,
                'total_penalty': penalty
            }
    
    def get_statistics(self, days: int = 30) -> Dict:
        """Get statistics for the last N days"""
        end_date = datetime.now(IST).date()
        start_date = end_date - timedelta(days=days)
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total penalties
            cursor.execute("""
                SELECT SUM(total_penalty) FROM daily_summary
                WHERE date BETWEEN ? AND ?
            """, (start_date, end_date))
            total_penalty = cursor.fetchone()[0] or 0
            
            # Wake-up success rate
            cursor.execute("""
                SELECT COUNT(*) FROM daily_summary
                WHERE date BETWEEN ? AND ? AND wake_up_photo_uploaded = TRUE
            """, (start_date, end_date))
            wake_up_success = cursor.fetchone()[0] or 0
            
            # Total cigarettes
            cursor.execute("""
                SELECT SUM(cigarettes_count) FROM daily_summary
                WHERE date BETWEEN ? AND ?
            """, (start_date, end_date))
            total_cigarettes = cursor.fetchone()[0] or 0
            
            # Daily breakdown
            cursor.execute("""
                SELECT date, wake_up_photo_uploaded, cigarettes_count, total_penalty
                FROM daily_summary
                WHERE date BETWEEN ? AND ?
                ORDER BY date DESC
                LIMIT 10
            """, (start_date, end_date))
            recent_days = cursor.fetchall()
            
            return {
                'period_days': days,
                'start_date': str(start_date),
                'end_date': str(end_date),
                'total_penalty': total_penalty,
                'wake_up_success_count': wake_up_success,
                'wake_up_success_rate': round(wake_up_success / days * 100, 1) if days > 0 else 0,
                'total_cigarettes': total_cigarettes,
                'avg_cigarettes_per_day': round(total_cigarettes / days, 1) if days > 0 else 0,
                'recent_days': [
                    {
                        'date': str(row[0]),
                        'wake_up_photo': row[1],
                        'cigarettes': row[2],
                        'penalty': row[3]
                    }
                    for row in recent_days
                ]
            }

# Initialize database
db = HabitDatabase()

class HabitTrackerBot:
    """Telegram bot for habit tracking"""
    
    def __init__(self, token: str, user_id: int):
        self.token = token
        self.user_id = user_id
        self.bot = Bot(token=token)
        self.application = Application.builder().token(token).build()
        self.scheduler = AsyncIOScheduler(timezone=IST)
        
        # Register handlers
        self.register_handlers()
        
        # Schedule daily check
        self.schedule_daily_check()
    
    def register_handlers(self):
        """Register command and message handlers"""
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        self.application.add_handler(CommandHandler("cigarette", self.cigarette_command))
        self.application.add_handler(CommandHandler("smoke", self.cigarette_command))
        self.application.add_handler(MessageHandler(filters.PHOTO, self.photo_handler))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        if update.effective_user.id != self.user_id:
            await update.message.reply_text("Sorry, this bot is private.")
            return
        
        welcome_message = """
🎯 Welcome to Habit Accountability Tracker!

This bot helps you stay accountable with financial penalties:
• 📸 Upload wake-up photo by 6:10 AM IST → Avoid ₹50 penalty
• 🚬 Log cigarettes → ₹300 penalty each

Commands:
/status - Today's summary
/stats - Last 30 days statistics
/cigarette or /smoke - Log a cigarette
/help - Show this message

Just send a photo before 6:10 AM to log your wake-up!
        """
        await update.message.reply_text(welcome_message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        if update.effective_user.id != self.user_id:
            return
        
        await self.start_command(update, context)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        if update.effective_user.id != self.user_id:
            return
        
        summary = db.get_today_summary()
        
        status_message = f"""
📊 Today's Status ({summary['date']})

📸 Wake-up photo: {'✅ Uploaded' if summary['wake_up_photo_uploaded'] else '❌ Not uploaded'}
🚬 Cigarettes: {summary['cigarettes_count']}
💰 Total penalty today: ₹{summary['total_penalty']}

{'🎉 Great job staying on track!' if summary['total_penalty'] == 0 else '⚠️ Keep pushing for better habits!'}
        """
        
        await update.message.reply_text(status_message)
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /stats command"""
        if update.effective_user.id != self.user_id:
            return
        
        stats = db.get_statistics(30)
        
        stats_message = f"""
📈 Last 30 Days Statistics

💰 Total penalties: ₹{stats['total_penalty']}
📸 Wake-up success: {stats['wake_up_success_count']}/30 days ({stats['wake_up_success_rate']}%)
🚬 Total cigarettes: {stats['total_cigarettes']} (avg {stats['avg_cigarettes_per_day']}/day)

Recent Days:
"""
        
        for day in stats['recent_days'][:5]:
            wake_up_emoji = "✅" if day['wake_up_photo'] else "❌"
            stats_message += f"\n{day['date']}: {wake_up_emoji} | 🚬 {day['cigarettes']} | ₹{day['penalty']}"
        
        await update.message.reply_text(stats_message)
    
    async def cigarette_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /cigarette or /smoke command"""
        if update.effective_user.id != self.user_id:
            return
        
        # Get note if provided
        note = ' '.join(context.args) if context.args else None
        
        if db.log_cigarette(note):
            await update.message.reply_text(
                f"🚬 Cigarette logged.\n"
                f"💰 ₹{CIGARETTE_PENALTY} penalty applied.\n\n"
                f"Remember: Every cigarette counts. You can do better!"
            )
        else:
            await update.message.reply_text("❌ Error logging cigarette. Please try again.")
    
    async def photo_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle photo uploads"""
        if update.effective_user.id != self.user_id:
            return
        
        now = datetime.now(IST)
        file_id = update.message.photo[-1].file_id
        
        if db.log_wake_up_photo(now, file_id):
            # Check if it's before deadline
            current_time = now.time()
            if current_time <= WAKE_UP_DEADLINE:
                await update.message.reply_text(
                    f"✅ Wake-up photo received at {now.strftime('%I:%M %p')}!\n"
                    f"🎉 No penalty today. Great job!"
                )
            else:
                await update.message.reply_text(
                    f"📸 Photo received at {now.strftime('%I:%M %p')}\n"
                    f"⚠️ After 6:10 AM deadline - penalty may have been applied.\n"
                    f"Try to upload before 6:10 AM tomorrow!"
                )
        else:
            await update.message.reply_text("❌ Error saving photo. Please try again.")
    
    def schedule_daily_check(self):
        """Schedule daily check at 6:10 AM IST"""
        self.scheduler.add_job(
            self.check_wake_up_photo,
            CronTrigger(hour=6, minute=10, timezone=IST),
            id='wake_up_check',
            replace_existing=True
        )
        logger.info("Scheduled daily wake-up check at 6:10 AM IST")
    
    async def check_wake_up_photo(self):
        """Check if wake-up photo was uploaded"""
        today = datetime.now(IST).date()
        
        if db.apply_wake_up_penalty(today):
            # Send notification about penalty
            try:
                await self.bot.send_message(
                    chat_id=self.user_id,
                    text=f"⚠️ No wake-up photo received by 6:10 AM!\n"
                         f"💰 ₹{WAKE_UP_PENALTY} penalty applied.\n\n"
                         f"Don't forget tomorrow! 📸"
                )
            except Exception as e:
                logger.error(f"Error sending penalty notification: {e}")
        else:
            logger.info(f"Wake-up photo found for {today}, no penalty applied")
    
    async def start_bot(self):
        """Start the bot and scheduler"""
        logger.info("Starting Habit Tracker Bot...")
        self.scheduler.start()
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        logger.info("Bot started successfully!")
    
    async def stop_bot(self):
        """Stop the bot and scheduler"""
        logger.info("Stopping Habit Tracker Bot...")
        self.scheduler.shutdown()
        await self.application.updater.stop()
        await self.application.stop()
        await self.application.shutdown()
        logger.info("Bot stopped successfully!")

# Global bot instance
bot_instance: Optional[HabitTrackerBot] = None

async def initialize_bot():
    """Initialize the Telegram bot"""
    global bot_instance
    
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    user_id = os.getenv('TELEGRAM_USER_ID')
    
    if not token or not user_id:
        logger.error("TELEGRAM_BOT_TOKEN or TELEGRAM_USER_ID not set!")
        return False
    
    try:
        bot_instance = HabitTrackerBot(token, int(user_id))
        await bot_instance.start_bot()
        return True
    except Exception as e:
        logger.error(f"Error initializing bot: {e}")
        return False

async def shutdown_bot():
    """Shutdown the Telegram bot"""
    global bot_instance
    
    if bot_instance:
        await bot_instance.stop_bot()
        bot_instance = None

# API helper functions
def get_today_summary() -> Dict:
    """Get today's summary (for REST API)"""
    return db.get_today_summary()

def get_statistics(days: int = 30) -> Dict:
    """Get statistics (for REST API)"""
    return db.get_statistics(days)

def manual_log_cigarette(note: str = None) -> bool:
    """Manually log a cigarette (for REST API)"""
    return db.log_cigarette(note)
