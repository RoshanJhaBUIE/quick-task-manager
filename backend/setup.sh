#!/bin/bash

# Setup script for Habit Tracker Telegram Bot

echo "🚀 Setting up Habit Tracker Telegram Bot..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your TELEGRAM_BOT_TOKEN"
    echo "   Get your token from @BotFather on Telegram"
else
    echo "✅ .env file already exists"
fi

# Install dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Initialize database
echo "🗄️  Initializing database..."
python -c "from main import init_database; init_database()"

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your TELEGRAM_BOT_TOKEN"
echo "2. Run: python main.py"
echo ""
echo "To get a bot token:"
echo "1. Open Telegram"
echo "2. Search for @BotFather"
echo "3. Send /newbot command"
echo "4. Follow instructions and copy the token"
