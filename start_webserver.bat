@echo off
REM RokTracker Web Dashboard Startup Script
REM This script starts the FastAPI web server

echo ========================================
echo   RokTracker Web Dashboard
echo ========================================
echo.
echo Starting web server...
echo Dashboard will be available at: http://localhost:8080
echo API Documentation at: http://localhost:8080/docs
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Start the server
python webserver.py

pause
