@echo off
REM FOUZANA ERP - Launch Script with proper PATH
REM Ensures Node.js and pnpm are in PATH

title FOUZANA ERP - Starting Services

set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

REM Add Node.js and pnpm to PATH - use full paths directly
set "PATH=C:\Program Files\nodejs;%APPDATA%\npm;%PATH%"

echo ╔══════════════════════════════════════════════════════════════════╗
echo ║                  FOUZANA ERP - Quick Start                        ║
echo ║        Premium ERP for Food Trading Business                      ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

echo Checking prerequisites...

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.11+ from https://python.org
    pause
    exit /b 1
) else (
    for /f "tokens=*" %%i in ('python --version') do echo [OK] Python: %%i
)

REM Check Node.js (now with correct PATH)
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found. Checked: C:\Program Files\nodejs
    pause
    exit /b 1
) else (
    for /f "tokens=*" %%i in ('node --version') do echo [OK] Node.js: %%i
)

REM Check pnpm
pnpm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] pnpm not found. Checked: %APPDATA%\npm
    pause
    exit /b 1
) else (
    for /f "tokens=*" %%i in ('pnpm --version') do echo [OK] pnpm: %%i
)

echo.
echo ================================================================
echo  Setting up Backend
echo ================================================================

cd /d "%SCRIPT_DIR%\backend"

REM Create venv if not exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
)

REM Activate venv
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing backend dependencies...
if exist requirements.txt (
    REM Try uv first
    uv --version >nul 2>&1
    if not errorlevel 1 (
        uv pip install -r requirements.txt -q
    ) else (
        pip install -r requirements.txt -q
    )
    echo [OK] Backend dependencies installed
)

REM Create .env if not exists
if not exist .env (
    echo Creating .env file...
    echo # FOUZANA ERP Configuration> .env
    echo ENVIRONMENT=development>> .env
    echo DEBUG=true>> .env
    echo.>> .env
    echo # Database (SQLite for dev)>> .env
    echo DATABASE_URL=sqlite+aiosqlite:///./fouzana.db>> .env
    echo.>> .env
    echo # Security>> .env
    echo SECRET_KEY=dev-secret-key-change-in-production>> .env
    echo ALGORITHM=HS256>> .env
    echo ACCESS_TOKEN_EXPIRE_MINUTES=30>> .env
    echo REFRESH_TOKEN_EXPIRE_DAYS=7>> .env
    echo.>> .env
    echo # CORS>> .env
    echo CORS_ORIGINS=["http://localhost:5173", "http://127.0.0.1:5173"]>> .env
    echo.>> .env
    echo # Localization>> .env
    echo DEFAULT_LANGUAGE=fr>> .env
    echo DEFAULT_TIMEZONE=Africa/Casablanca>> .env
    echo DEFAULT_CURRENCY=MAD>> .env
    echo [OK] .env file created
)

REM Run migrations
echo Running database migrations...
alembic upgrade head
echo [OK] Database migrated

echo.
echo ================================================================
echo  Setting up Frontend
echo ================================================================

cd /d "%SCRIPT_DIR%\frontend"

REM Install frontend dependencies
if not exist node_modules (
    echo Installing frontend dependencies with pnpm...
    pnpm install
    echo [OK] Frontend dependencies installed
) else (
    echo [OK] Frontend dependencies already installed
)

REM Create .env if not exists
if not exist .env (
    echo Creating frontend .env...
    echo VITE_API_URL=http://localhost:8000/api/v1> .env
    echo VITE_APP_TITLE=FOUZANA ERP>> .env
    echo VITE_DEFAULT_LANGUAGE=fr>> .env
    echo VITE_DEFAULT_CURRENCY=MAD>> .env
    echo [OK] Frontend .env created
)

echo.
echo ================================================================
echo  Starting FOUZANA ERP Services
echo ================================================================
echo.
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo   Frontend: http://localhost:5173
echo   Health:   http://localhost:8000/health
echo.
echo   Demo Login: admin / Admin123!
echo   Press Ctrl+C to stop all services
echo.

REM Start backend in new window
cd /d "%SCRIPT_DIR%\backend"
call venv\Scripts\activate.bat
start "FOUZANA Backend" cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

REM Wait for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend in new window
cd /d "%SCRIPT_DIR%\frontend"
start "FOUZANA Frontend" cmd /k "pnpm run dev"

echo.
echo [OK] Both services started in separate windows
echo [INFO] Close the windows to stop the services
echo.
pause