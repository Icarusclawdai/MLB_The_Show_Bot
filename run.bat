@echo off
REM MLB The Show 25 Bot - Windows Launcher

cls
echo =========================================
echo MLB The Show 25 Automation Bot
echo =========================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python 3 is not installed or not in PATH!
    echo Please install Python 3 from https://www.python.org/
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo + %PYTHON_VERSION% found

echo.
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo =========================================
echo Starting MLB The Show 25 Bot
echo =========================================
echo.
echo Settings GUI will open shortly...
echo Close the GUI window or press Ctrl+C in console to stop
echo.

REM Run the bot
python mlb_bot.py

echo.
echo Bot stopped. Goodbye!
pause
