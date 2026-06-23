@echo off
REM Drag HEIC files onto this file to convert them to PNG.
setlocal
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo Run setup.bat first ^(double-click it^).
  pause
  exit /b 1
)
if "%~1"=="" (
  echo Drag one or more HEIC files onto this file to make PNGs.
  pause
  exit /b 0
)
"venv\Scripts\python.exe" "%~dp0convert.py" --to png %*
echo.
pause
