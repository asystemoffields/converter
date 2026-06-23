@echo off
REM ===== heic2img web app — one-time setup (optional) =====
REM start.bat sets itself up on first run, so this is only here if you want
REM to pre-install without launching.
setlocal
cd /d "%~dp0"
where py >nul 2>nul && (set "PY=py") || (set "PY=python")
%PY% --version >nul 2>nul || (echo Install Python 3 from python.org first ^(Add to PATH^). & pause & exit /b 1)
%PY% -m venv venv || (echo venv creation failed & pause & exit /b 1)
call "venv\Scripts\python.exe" -m pip install --upgrade pip
call "venv\Scripts\python.exe" -m pip install -r requirements.txt || (echo install failed & pause & exit /b 1)
echo.
echo Setup complete. Double-click start.bat to launch the converter.
pause
