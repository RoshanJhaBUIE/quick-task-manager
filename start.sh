#!/bin/bash
# Quick start script for Habit Accountability Tracker

echo "🎯 Starting Habit Accountability Tracker..."
echo ""

# Check if .env file exists
if [ ! -f backend/.env ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from template..."
    cp backend/.env.example backend/.env
    echo ""
    echo "📝 Please edit backend/.env and add your:"
    echo "   - TELEGRAM_BOT_TOKEN (from @BotFather)"
    echo "   - TELEGRAM_USER_ID (from @userinfobot)"
    echo ""
    echo "Then run this script again."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "📥 Installing dependencies..."
cd backend
pip install -q -r requirements.txt

# Start the server
echo ""
echo "🚀 Starting server..."
echo "   API: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo "   Bot: Check your Telegram!"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
