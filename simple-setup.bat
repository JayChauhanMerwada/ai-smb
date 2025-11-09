@echo off
REM Simple AI Project Manager - No Docker Setup

cls
echo.
echo ========================================
echo AI Project Manager - Simple Setup
echo ========================================
echo.
echo This will run everything locally (no Docker)
echo.

echo [1/3] Checking Python...
python --version
if errorlevel 1 (
    echo ERROR: Python not installed
    pause
    exit /b 1
)
echo.

echo [2/3] Checking Node.js...
node --version
if errorlevel 1 (
    echo ERROR: Node.js not installed
    echo Download from: https://nodejs.org
    pause
    exit /b 1
)
echo.

echo [3/3] Installing dependencies...
echo.
echo Installing Python packages...
cd backend
python -m pip install -r requirements-simple.txt
if errorlevel 1 (
    echo ERROR: Failed to install Python packages
    pause
    exit /b 1
)
echo.

echo Installing Node packages...
cd ..\frontend
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install Node packages
    pause
    exit /b 1
)
cd ..
echo.

echo ========================================
echo ✅ Setup Complete!
echo ========================================
echo.
echo Next, open 2 terminals and run:
echo.
echo Terminal 1 (Backend):
echo   cd backend
echo   python -m uvicorn main_simple:app --reload --host 0.0.0.0 --port 8000
echo.
echo Terminal 2 (Frontend):
echo   cd frontend
echo   npm run dev
echo.
echo Then visit: http://localhost:3000
echo.
pause