@echo off
chcp 65001 >nul
title Auto-Forwarder Pro - Global Bot

echo 🚀 Starting Auto-Forwarder Pro - Global Bot...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/update dependencies
echo 📥 Installing dependencies...
pip install -r requirements.txt

REM Check if .env file exists
if not exist ".env" (
    echo ⚠️  Warning: .env file not found!
    echo 📝 Please create a .env file with your bot credentials:
    echo    TELEGRAM_BOT_TOKEN=your_bot_token
    echo    TELEGRAM_API_ID=your_api_id
    echo    TELEGRAM_API_HASH=your_api_hash
    echo.
    echo Continuing with default settings...
)

REM Create logs directory if it doesn't exist
if not exist "logs" mkdir logs

REM Start the bot
echo 🔄 Starting bot...
echo 📝 Logs will be saved to logs\bot.log
echo 🛑 Press Ctrl+C to stop the bot
echo.

REM Start the bot
python tgot.py

echo.
echo Bot stopped. Press any key to exit...
pause >nul
