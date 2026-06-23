@echo off
REM ===== heic2img drag-and-drop — Windows setup =====
REM Double-click this once to install. Needs Python 3 (python.org, "Add to PATH").
setlocal
cd /d "%~dp0"
echo Setting up heic2img...
where py >nul 2>nul && (set "PY=py") || (set "PY=python")
%PY% --version >nul 2>nul || (echo Install Python 3 from https://www.python.org/downloads/ first ^(Add to PATH^). & pause & exit /b 1)
%PY% -m venv venv || (echo venv creation failed & pause & exit /b 1)
call "venv\Scripts\python.exe" -m pip install --upgrade pip
call "venv\Scripts\python.exe" -m pip install pillow pillow-heif || (echo install failed ^(check internet^) & pause & exit /b 1)
echo.
echo Done. Drag HEIC files onto heic2img.bat (JPEG) or the PNG bat.
pause
