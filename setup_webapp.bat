@echo off
REM RokTracker Web Dashboard Setup Script
REM This script helps you set up the web dashboard

echo ========================================
echo   RokTracker Web Dashboard Setup
echo ========================================
echo.

REM Check Python
echo [1/4] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.12+ from https://www.python.org/
    pause
    exit /b 1
)
echo   ✓ Python is installed
echo.

REM Check Node.js
echo [2/4] Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 18+ from https://nodejs.org/
    pause
    exit /b 1
)
echo   ✓ Node.js is installed
echo.

REM Install Python dependencies
echo [3/4] Installing Python dependencies...
echo   This may take a few minutes...
pip install -r requirements_webapp.txt
if errorlevel 1 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)
echo   ✓ Python dependencies installed
echo.

REM Install Node.js dependencies
echo [4/4] Installing Node.js dependencies...
echo   This may take several minutes...
cd webapp
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install Node.js dependencies
    cd ..
    pause
    exit /b 1
)
cd ..
echo   ✓ Node.js dependencies installed
echo.

echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo Next steps:
echo   1. Start the backend:  python webserver.py
echo   2. Start the frontend: cd webapp ^&^& npm run dev
echo   3. Open http://localhost:3000 in your browser
echo.
echo Or use the provided scripts:
echo   - start_webserver.bat (backend)
echo   - cd webapp ^&^& npm run dev (frontend)
echo.
echo See QUICKSTART_WEBAPP.md for detailed instructions.
echo ========================================
pause
