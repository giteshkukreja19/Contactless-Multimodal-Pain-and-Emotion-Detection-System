@echo off
REM Healthcare Monitoring System - Quick Start (Windows)

echo.
echo ================================================
echo  AI Healthcare Monitoring System - Quick Starter
echo ================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo [OK] %PYTHON_VER%
echo.

REM Create venv if not exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing dependencies...
pip install -q -r requirements_smart.txt

echo.
echo [OK] Setup complete!
echo.

REM Get IP address
for /f "tokens=2 delims=:" %%i in ('ipconfig ^| find "IPv4"') do set IP=%%i
for /f "tokens=*" %%a in ("%IP%") do set IP=%%a

echo.
echo ================================================
echo         SYSTEM READY TO START
echo ================================================
echo.
echo Starting server...
echo.
echo Dashboard (Laptop):
echo   - http://localhost:5001
echo   - http://%IP%:5001
echo.
echo Patient Monitor (Mobile):
echo   - http://%IP%:5001/monitor
echo.
echo API Endpoint:
echo   - POST http://%IP%:5001/api/upload_frame
echo.
echo Tips:
echo   * On mobile: Enter server "%IP%:5001" (no http://)
echo   * Both devices must be on same network
echo   * Stop with: Ctrl+C
echo.
echo ================================================
echo.

python app_smart.py
pause
