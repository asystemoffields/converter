@echo off
REM ===== heic2img web app — Windows launcher =====
REM Double-click to start. On first run it sets itself up automatically.
setlocal
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
  where py >nul 2>nul && (set "PY=py") || (set "PY=python")
  %PY% --version >nul 2>nul
  if errorlevel 1 (
    echo.
    echo Python 3 was not found. Install it from https://www.python.org/downloads/
    echo and CHECK "Add Python to PATH" during install, then run this again.
    echo.
    pause
    exit /b 1
  )
  echo First-time setup, please wait ^(this downloads the converter^)...
  %PY% -m venv venv || (echo Setup failed. & pause & exit /b 1)
  call "venv\Scripts\python.exe" -m pip install --upgrade pip
  call "venv\Scripts\python.exe" -m pip install -r requirements.txt || (echo Install failed ^(check internet^). & pause & exit /b 1)
)

echo Starting the converter... your browser will open in a moment.
echo Keep this window open while you use the app. Close it to stop.
echo.
"venv\Scripts\python.exe" "%~dp0app.py"
pause
