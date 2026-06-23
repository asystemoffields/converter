@echo off
REM Drag HEIC files onto this file to convert them to JPEG.
REM Or run from a terminal with options, e.g.:
REM   heic2img.bat photo.heic --to both --quality 95 --resize longest --longest 2048
setlocal
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo The environment is not set up yet. Please run setup.bat first ^(double-click it^).
  pause
  exit /b 1
)
if "%~1"=="" (
  echo Usage:
  echo   - Drag one or more HEIC files onto this .bat to make JPEGs, OR
  echo   - heic2img.bat ^<files-or-folder^> [--to jpg^|png^|both] [--quality N] [resize flags]
  pause
  exit /b 0
)
"venv\Scripts\python.exe" "%~dp0convert.py" %*
echo.
pause
