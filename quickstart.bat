@echo off
echo ========================================
echo Civil Service Evaluation System
echo Quick Start Script
echo ========================================
echo.

echo Step 1: Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error installing dependencies!
    pause
    exit /b 1
)
echo.

echo Step 2: Setting up database...
python setup.py
if %errorlevel% neq 0 (
    echo Error setting up database!
    pause
    exit /b 1
)
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Starting development server...
echo Press Ctrl+C to stop the server
echo.
python manage.py runserver
