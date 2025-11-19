@echo off
REM Setup script for Windows

echo ================================================
echo AI Stock Price Predictor - Setup
echo ================================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10 or higher from python.org
    pause
    exit /b 1
)

echo Creating virtual environment...
python -m venv venv

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ================================================
echo Setup completed successfully!
echo ================================================
echo.
echo To run the application:
echo   1. Run run.bat
echo   OR
echo   2. Manual: venv\Scripts\activate.bat
echo             python main.py
echo.

pause
