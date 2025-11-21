"""
Telegram Bot for Habit Tracking with Automatic Deductions
Tracks wake-up photos and cigarette smoking with penalty system.
"""

import asyncio
import logging
from datetime import datetime, time, timedelta
from typing import Dict, Optional
import json
import os
from pathlib import Path
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode
import pytz

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Timezone configuration
IST = pytz.timezone('Asia/Kolkata')

# Deduction amounts
WAKE_UP_PENALTY = 50  # Rupees
CIGARETTE_PENALTY = 300  # Rupees

# Wake-up time window (IST)
WAKE_UP_START = time(6, 0)  # 6:00 AM
WAKE_UP_END = time(6, 10)  # 6:10 AM

# Data storage file
DATA_FILE = Path("user_data.json")


class UserData:
    """Manages user data storage and retrieval"""
    
    def __init__(self):
        self.data: Dict = {}
        self.load_data()
    
    def load_data(self):
        """Load user data from file"""
        if DATA_FILE.exists():
            try:
                with open(DATA_FILE, 'r') as f:
                    self.data = json.load(f)
                logger.info(f"Loaded data for {len(self.data)} users")
            except Exception as e:
                logger.error(f"Error loading data: {e}")
                self.data = {}
        else:
            self.data = {}
    
    def save_data(self):
        """Save user data to file"""
        try:
            with open(DATA_FILE, 'w') as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving data: {e}")
    
    def get_user(self, user_id: int) -> Dict:
        """Get or create user data"""
        if str(user_id) not in self.data:
            self.data[str(user_id)] = {
                'total_deductions': 0,
                'wake_up_photos': [],
                'missed_wake_ups': [],
                'cigarette_events': [],
                'deductions': [],
                'created_at': datetime.now(IST).isoformat()
            }
        return self.data[str(user_id)]
    
    def add_wake_up_photo(self, user_id: int, timestamp: datetime):
        """Record a wake-up photo"""
        user = self.get_user(user_id)
        user['wake_up_photos'].append({
            'timestamp': timestamp.isoformat(),
            'date': timestamp.date().isoformat()
        })
        self.save_data()
    
    def add_missed_wake_up(self, user_id: int, date: str, deduction: int):
        """Record a missed wake-up"""
        user = self.get_user(user_id)
        user['missed_wake_ups'].append({
            'date': date,
            'deduction': deduction,
            'timestamp': datetime.now(IST).isoformat()
        })
        user['total_deductions'] += deduction
        user['deductions'].append({
            'type': 'missed_wake_up',
            'amount': deduction,
            'date': date,
            'timestamp': datetime.now(IST).isoformat()
        })
        self.save_data()
    
    def add_cigarette_event(self, user_id: int, timestamp: datetime):
        """Record a cigarette smoking event"""
        user = self.get_user(user_id)
        user['cigarette_events'].append({
            'timestamp': timestamp.isoformat(),
            'date': timestamp.date().isoformat()
        })
        user['total_deductions'] += CIGARETTE_PENALTY
        user['deductions'].append({
            'type': 'cigarette',
            'amount': CIGARETTE_PENALTY,
            'timestamp': timestamp.isoformat(),
            'date': timestamp.date().isoformat()
        })
        self.save_data()
    
    def get_today_wake_up(self, user_id: int, date: str) -> Optional[Dict]:
        """Check if user uploaded wake-up photo today"""
        user = self.get_user(user_id)
        for photo in user['wake_up_photos']:
            if photo.get('date') == date:
                return photo
        return None


# Global user data manager
user_data = UserData()


def is_in_wake_up_window(timestamp: datetime) -> bool:
    """Check if timestamp is within wake-up window (6:00-6:10 AM IST)"""
    ist_time = timestamp.astimezone(IST)
    time_only = ist_time.time()
    return WAKE_UP_START <= time_only <= WAKE_UP_END


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    welcome_message = f"""
👋 Welcome, {user_name}!

I'm your habit tracking bot with automatic deductions:

📸 **Wake-Up Photo Rule:**
• Upload a photo between 6:00 AM - 6:10 AM IST
• If you miss it, ₹50 will be deducted automatically

🚭 **Cigarette Tracking:**
• Use /smoke command when you smoke
• Each cigarette = ₹300 deduction

📊 **Commands:**
/start - Show this message
/status - Check your current deductions and stats
/smoke - Record a cigarette
/history - View your deduction history
/help - Show help message

Let's build better habits together! 💪
"""
    await update.message.reply_text(welcome_message)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """
📖 **How It Works:**

1. **Wake-Up Photos:**
   - Every day, upload a photo between 6:00 AM - 6:10 AM IST
   - The bot automatically checks if you uploaded on time
   - If you miss the window, ₹50 is deducted at 6:11 AM

2. **Cigarette Tracking:**
   - Use `/smoke` command whenever you smoke
   - Each cigarette = ₹300 deduction
   - Be honest! 🎯

3. **Check Your Status:**
   - Use `/status` to see total deductions
   - Use `/history` to see detailed records

**Time Zone:** All times are in IST (Indian Standard Time)

Stay accountable! 💪
"""
    await update.message.reply_text(help_text)


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command - show user statistics"""
    user_id = update.effective_user.id
    user = user_data.get_user(user_id)
    
    total_deductions = user['total_deductions']
    wake_up_count = len(user['wake_up_photos'])
    missed_count = len(user['missed_wake_ups'])
    cigarette_count = len(user['cigarette_events'])
    
    # Check today's status
    today = datetime.now(IST).date().isoformat()
    today_wake_up = user_data.get_today_wake_up(user_id, today)
    
    status_message = f"""
📊 **Your Status:**

💰 **Total Deductions:** ₹{total_deductions}

📸 **Wake-Up Photos:**
• Successful: {wake_up_count}
• Missed: {missed_count}
• Today: {'✅ Uploaded' if today_wake_up else '⏳ Not yet'}

🚭 **Cigarettes:**
• Total recorded: {cigarette_count}
• Total penalty: ₹{cigarette_count * CIGARETTE_PENALTY}

📅 **Today's Status:**
• Wake-up photo: {'✅ Done' if today_wake_up else '❌ Not uploaded yet'}
• Current time: {datetime.now(IST).strftime('%I:%M %p IST')}

Keep going! 💪
"""
    await update.message.reply_text(status_message)


async def smoke_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /smoke command - record cigarette smoking"""
    user_id = update.effective_user.id
    timestamp = datetime.now(IST)
    
    user_data.add_cigarette_event(user_id, timestamp)
    
    user = user_data.get_user(user_id)
    total_cigarettes = len(user['cigarette_events'])
    total_penalty = total_cigarettes * CIGARETTE_PENALTY
    
    message = f"""
🚭 **Cigarette Recorded**

Time: {timestamp.strftime('%I:%M %p IST')}
Date: {timestamp.strftime('%B %d, %Y')}

💰 **Deduction:** ₹{CIGARETTE_PENALTY}
📊 **Total Cigarettes:** {total_cigarettes}
💸 **Total Penalty:** ₹{total_penalty}

Stay strong! You can do this! 💪
"""
    await update.message.reply_text(message)


async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /history command - show deduction history"""
    user_id = update.effective_user.id
    user = user_data.get_user(user_id)
    
    deductions = user['deductions']
    
    if not deductions:
        await update.message.reply_text("📝 No deductions recorded yet. Keep it up! 🎉")
        return
    
    # Get last 10 deductions
    recent_deductions = deductions[-10:]
    recent_deductions.reverse()
    
    history_text = "📜 **Recent Deductions (Last 10):**\n\n"
    
    for deduction in recent_deductions:
        ded_type = deduction['type']
        amount = deduction['amount']
        timestamp = datetime.fromisoformat(deduction['timestamp'])
        
        if ded_type == 'missed_wake_up':
            history_text += f"📸 Missed Wake-Up\n"
            history_text += f"   Date: {deduction['date']}\n"
        elif ded_type == 'cigarette':
            history_text += f"🚭 Cigarette\n"
            history_text += f"   Date: {timestamp.strftime('%B %d, %Y')}\n"
        
        history_text += f"   Amount: ₹{amount}\n"
        history_text += f"   Time: {timestamp.strftime('%I:%M %p IST')}\n\n"
    
    history_text += f"💰 **Total Deductions:** ₹{user['total_deductions']}"
    
    await update.message.reply_text(history_text)


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle photo uploads - check if it's a wake-up photo"""
    user_id = update.effective_user.id
    timestamp = datetime.now(IST)
    
    if is_in_wake_up_window(timestamp):
        # Valid wake-up photo
        user_data.add_wake_up_photo(user_id, timestamp)
        
        message = f"""
✅ **Wake-Up Photo Received!**

Time: {timestamp.strftime('%I:%M %p IST')}
Date: {timestamp.strftime('%B %d, %Y')}

Great job! You're on time! 🎉
Keep up the good work! 💪
"""
        await update.message.reply_text(message)
    else:
        # Photo uploaded outside window
        current_time = timestamp.time()
        
        if current_time < WAKE_UP_START:
            message = f"""
⏰ **Too Early!**

Current time: {timestamp.strftime('%I:%M %p IST')}
Wake-up window: 6:00 AM - 6:10 AM IST

Please upload your photo between 6:00 AM - 6:10 AM IST
"""
        elif current_time > WAKE_UP_END:
            # Check if already uploaded today
            today = timestamp.date().isoformat()
            today_wake_up = user_data.get_today_wake_up(user_id, today)
            
            if today_wake_up:
                message = f"""
✅ **Already Uploaded Today**

You already uploaded your wake-up photo at:
{datetime.fromisoformat(today_wake_up['timestamp']).strftime('%I:%M %p IST')}

This photo won't count as today's wake-up photo.
"""
            else:
                message = f"""
⏰ **Too Late!**

Current time: {timestamp.strftime('%I:%M %p IST')}
Wake-up window: 6:00 AM - 6:10 AM IST

You missed today's window. ₹50 will be deducted.
"""
        else:
            message = "Photo received, but there was an issue processing it."
        
        await update.message.reply_text(message)


async def check_missed_wake_ups(context: ContextTypes.DEFAULT_TYPE):
    """Scheduled task to check for missed wake-up photos"""
    now = datetime.now(IST)
    current_time = now.time()
    
    # Run at 6:11 AM IST to check for missed wake-ups
    if current_time.hour == 6 and current_time.minute == 11:
        today = now.date().isoformat()
        
        # Check all users
        for user_id_str, user in user_data.data.items():
            user_id = int(user_id_str)
            
            # Check if user uploaded today
            today_wake_up = user_data.get_today_wake_up(user_id, today)
            
            if not today_wake_up:
                # User missed wake-up, apply deduction
                user_data.add_missed_wake_up(user_id, today, WAKE_UP_PENALTY)
                
                # Send notification
                try:
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=f"""
❌ **Missed Wake-Up Photo**

Date: {now.strftime('%B %d, %Y')}
Time Window: 6:00 AM - 6:10 AM IST

💰 **Deduction:** ₹{WAKE_UP_PENALTY}
📊 **Total Deductions:** ₹{user_data.get_user(user_id)['total_deductions']}

Don't worry, tomorrow is a new day! Set your alarm and try again! ⏰
"""
                    )
                except Exception as e:
                    logger.error(f"Error sending missed wake-up notification to {user_id}: {e}")


async def post_init(application: Application) -> None:
    """Post-initialization setup"""
    # Schedule daily check for missed wake-ups
    job_queue = application.job_queue
    
    if job_queue:
        # Run check every minute (we'll filter by time in the function)
        job_queue.run_repeating(
            check_missed_wake_ups,
            interval=60,  # Check every minute
            first=10  # Start after 10 seconds
        )
        logger.info("Scheduled task for missed wake-up checks started")


def main():
    """Start the bot"""
    # Get bot token from environment variable
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN environment variable not set!")
        logger.error("Please set your Telegram bot token:")
        logger.error("export TELEGRAM_BOT_TOKEN='your_bot_token_here'")
        return
    
    # Create application
    application = Application.builder().token(bot_token).post_init(post_init).build()
    
    # Register handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("smoke", smoke_command))
    application.add_handler(CommandHandler("history", history_command))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    
    # Start the bot
    logger.info("Starting Telegram bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
