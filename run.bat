@echo off
REM Windows batch script for running BOGO Finder
echo 🚀 Starting BOGO Finder...

REM Check if virtual environment exists
if not exist "venv\Scripts\python.exe" (
    echo ❌ Virtual environment not found!
    echo 🔧 Please run setup first:
    echo    setup.bat
    pause
    exit /b 1
)

REM Check if .env exists
if not exist ".env" (
    echo ⚠️ Warning: .env file not found!
    echo 📝 Creating from template...
    if exist "env.example" (
        copy env.example .env
        echo ✅ Created .env file
        echo 📝 Please edit .env with your API keys before running
    ) else (
        echo ❌ env.example not found!
        pause
        exit /b 1
    )
)

echo 📍 API will be available at: http://localhost:8000
echo 📖 API docs will be at: http://localhost:8000/docs
echo 🛑 Press Ctrl+C to stop
echo.

REM Run the application
venv\Scripts\python.exe main.py

echo.
echo 👋 BOGO Finder stopped
pause
