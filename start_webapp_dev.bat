@echo off
REM RokTracker Web Dashboard - Development Mode
REM This script starts both backend and frontend servers

echo ========================================
echo   RokTracker Web Dashboard
echo   Development Mode
echo ========================================
echo.
echo Starting backend and frontend servers...
echo.
echo Backend: http://localhost:8080
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8080/docs
echo.
echo Press Ctrl+C to stop all servers
echo ========================================
echo.

REM Start backend in background
start "RokTracker Backend" cmd /k "python webserver.py"

REM Wait a bit for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend
cd webapp
start "RokTracker Frontend" cmd /k "npm run dev"
cd ..

echo.
echo Both servers started!
echo.
echo Check the opened windows for server status.
echo Close those windows to stop the servers.
echo.
pause
