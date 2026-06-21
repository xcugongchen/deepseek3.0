@echo off
title Portfolio Dashboard

echo.
echo ========================================
echo   Portfolio Dashboard - Quick Start
echo ========================================
echo.

cd /d "%~dp0"

:: Install deps
if not exist ".deps_installed" (
    echo [INFO] Installing Python deps...
    pip install -q -r requirements.txt
    echo [OK]   Python deps installed
    echo. > .deps_installed
)

if not exist "web\node_modules\vite" (
    echo [INFO] Installing Node deps...
    cd web && npm install --loglevel=error && cd ..
    echo [OK]   Node deps installed
)

if not exist "data\portfolio.db" (
    echo [INFO] Initializing database...
    python -c "import sys; sys.path.insert(0,'.'); from app.db.init import init_db; init_db()"
    echo [OK]   Database initialized
)

:: Kill old processes
for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":8000 " ^| findstr LISTENING') do taskkill /PID %%a /F >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":5173 " ^| findstr LISTENING') do taskkill /PID %%a /F >nul 2>&1
ping -n 2 127.0.0.1 >nul

:: Start backend with --reload (hot reload)
echo [INFO] Starting backend (FastAPI :8000, hot reload ON)...
start /B python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

:wait_backend
ping -n 2 127.0.0.1 >nul
netstat -ano 2>nul | findstr ":8000 " | findstr LISTENING >nul
if errorlevel 1 goto wait_backend
echo [OK]   Backend running (http://localhost:8000)

:: Start frontend (Vite has hot reload by default)
echo [INFO] Starting frontend (Vite :5173, hot reload ON)...
cd web
start /B npx vite --host 0.0.0.0 --port 5173
cd ..

:wait_frontend
ping -n 2 127.0.0.1 >nul
netstat -ano 2>nul | findstr ":5173 " | findstr LISTENING >nul
if errorlevel 1 goto wait_frontend
echo [OK]   Frontend running (http://localhost:5173)

echo.
echo ========================================
echo   All services started! (Hot Reload)
echo ========================================
echo.
echo   Frontend: http://localhost:5173
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo.
echo   Backend:  edit any .py file = auto restart
echo   Frontend: edit any .vue/.js  = auto refresh
echo.
echo   Close this window to stop all services
echo.

:: Open browser
start http://localhost:5173

:: Wait for user to close
pause >nul

:: Stop
for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":8000 " ^| findstr LISTENING') do taskkill /PID %%a /F >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano 2^>nul ^| findstr ":5173 " ^| findstr LISTENING') do taskkill /PID %%a /F >nul 2>&1
echo [OK] Services stopped
ping -n 3 127.0.0.1 >nul
