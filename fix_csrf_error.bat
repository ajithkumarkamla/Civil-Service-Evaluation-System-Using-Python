@echo off
echo ========================================
echo CSRF Error Fix Script
echo ========================================
echo.

echo Step 1: Clearing all sessions...
python manage.py clear_sessions
echo.

echo Step 2: Collecting static files...
python manage.py collectstatic --noinput
echo.

echo ========================================
echo Fix Applied Successfully!
echo ========================================
echo.
echo IMPORTANT: Follow these steps NOW:
echo.
echo 1. CLOSE ALL BROWSER WINDOWS
echo 2. Open a NEW INCOGNITO/PRIVATE window:
echo    - Chrome: Ctrl + Shift + N
echo    - Firefox: Ctrl + Shift + P
echo    - Edge: Ctrl + Shift + N
echo.
echo 3. Go to: http://127.0.0.1:8000/login/
echo 4. Login with: admin / admin123
echo.
echo ========================================
echo Starting Development Server...
echo ========================================
echo.

python manage.py runserver
