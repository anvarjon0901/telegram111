@echo off
echo ==================================
echo 🌟 Stars Shop Bot - Starting...
echo ==================================

REM Check if virtual environment exists
if not exist "venv\" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/Update dependencies
echo 📥 Installing dependencies...
pip install -r requirements.txt --quiet

REM Check if .env exists
if not exist ".env" (
    echo ❌ Error: .env file not found!
    echo 📝 Please create .env file from .env.example
    pause
    exit /b 1
)

REM Run bot
echo 🚀 Starting bot...
python main.py

pause