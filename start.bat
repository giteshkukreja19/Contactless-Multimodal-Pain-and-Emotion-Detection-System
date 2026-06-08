@echo off
title Healthcare Monitor
echo.
echo ============================================
echo   Healthcare Monitor - Starting on port 5001
echo ============================================
echo.

REM Check Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found.
    echo Install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during install.
    pause
    exit /b 1
)

REM Install dependencies if needed
echo Checking dependencies...
pip install flask flask-socketio eventlet opencv-python mediapipe deepface numpy --quiet

echo.
echo Starting server...
echo Open your browser at:  http://localhost:5001
echo.

python run.py --port 5001

pause
