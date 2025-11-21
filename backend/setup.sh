#!/bin/bash

# Setup script for Habit Tracking Telegram Bot

echo "🤖 Habit Tracking Telegram Bot Setup"
echo "===================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11 or higher."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed"
echo ""

# Check for .env file
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file and add your Telegram bot token!"
    echo "   Get your token from @BotFather on Telegram"
    echo ""
else
    echo "✅ .env file exists"
    echo ""
fi

# Check if token is set
source .env 2>/dev/null || true
if [ -z "$TELEGRAM_BOT_TOKEN" ] || [ "$TELEGRAM_BOT_TOKEN" == "your_bot_token_here" ]; then
    echo "⚠️  WARNING: TELEGRAM_BOT_TOKEN is not set in .env file"
    echo "   Please edit .env and add your bot token before running the bot"
    echo ""
fi

echo "✅ Setup complete!"
echo ""
echo "To run the bot:"
echo "  python main.py"
echo ""
echo "Or set the token as environment variable:"
echo "  export TELEGRAM_BOT_TOKEN='your_token_here'"
echo "  python main.py"
echo ""
