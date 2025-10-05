#!/bin/bash

# Auto-Forwarder Pro - Global Bot Startup Script
# This script starts the bot with auto-restart functionality

echo "🚀 Starting Auto-Forwarder Pro - Global Bot..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "📝 Please create a .env file with your bot credentials:"
    echo "   TELEGRAM_BOT_TOKEN=your_bot_token"
    echo "   TELEGRAM_API_ID=your_api_id"
    echo "   TELEGRAM_API_HASH=your_api_hash"
    echo ""
    echo "Continuing with default settings..."
fi

# Create logs directory if it doesn't exist
mkdir -p logs

# Start the bot with auto-restart
echo "🔄 Starting bot with auto-restart..."
echo "📝 Logs will be saved to logs/bot.log"
echo "🛑 Press Ctrl+C to stop the bot"

# Function to start bot
start_bot() {
    while true; do
        echo "$(date): Starting bot..."
        python tgot.py 2>&1 | tee -a logs/bot.log
        
        if [ $? -eq 0 ]; then
            echo "$(date): Bot stopped normally"
            break
        else
            echo "$(date): Bot crashed, restarting in 10 seconds..."
            sleep 10
        fi
    done
}

# Trap Ctrl+C to stop gracefully
trap 'echo -e "\n🛑 Stopping bot..."; exit 0' INT

# Start the bot
start_bot
