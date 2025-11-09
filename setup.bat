@echo off
REM AI Project Manager Setup Script for Windows - FIXED VERSION

cls
echo.
echo ========================================
echo AI Project Manager - Setup Script (v2)
echo ========================================
echo.

echo [1/6] Checking Docker installation...
docker --version
if errorlevel 1 (
    echo ERROR: Docker not installed. Please install Docker Desktop.
    pause
    exit /b 1
)
echo ✅ Docker found

echo.
echo [2/6] Checking Docker Compose...
docker-compose --version
if errorlevel 1 (
    echo ERROR: Docker Compose not installed.
    pause
    exit /b 1
)
echo ✅ Docker Compose found

echo.
echo [3/6] Cleaning previous builds...
docker-compose down
docker system prune -f
echo ✅ Cleaned

echo.
echo [4/6] Building images (fresh build)...
docker-compose build --no-cache
if errorlevel 1 (
    echo ERROR: Failed to build images
    echo.
    echo Troubleshooting:
    echo - Make sure Docker Desktop is running
    echo - Try running again
    echo - Check Docker logs: docker-compose logs
    pause
    exit /b 1
)
echo ✅ Images built successfully

echo.
echo [5/6] Starting services...
docker-compose up -d
if errorlevel 1 (
    echo ERROR: Failed to start services
    pause
    exit /b 1
)
echo ✅ Services started

echo.
echo [6/6] Waiting for services to be ready (45 seconds)...
timeout /t 45 /nobreak

echo.
echo ========================================
echo ✅ Setup Complete!
echo ========================================
echo.
echo Services are running:
echo   Frontend:  http://localhost:3000
echo   Backend:   http://localhost:8000
echo   API Docs:  http://localhost:8000/docs
echo   Database:  localhost:5432
echo.
echo Verify with:
echo   docker-compose ps
echo   curl http://localhost:8000/health
echo.
echo Useful commands:
echo   docker-compose logs -f        (View logs)
echo   docker-compose stop           (Stop services)
echo   docker-compose down -v        (Reset everything)
echo.
pause