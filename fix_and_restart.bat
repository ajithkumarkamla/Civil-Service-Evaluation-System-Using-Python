@echo off
echo ========================================
echo Fixing CSRF and DateTime Issues
echo ========================================
echo.

echo Step 1: Collecting static files...
python manage.py collectstatic --noinput
echo.

echo Step 2: Clearing old sessions...
python manage.py shell -c "from django.contrib.sessions.models import Session; Session.objects.all().delete(); print('Sessions cleared!')"
echo.

echo ========================================
echo Fixes Applied Successfully!
echo ========================================
echo.
echo Next Steps:
echo 1. Clear your browser cache (Ctrl + Shift + Delete)
echo    OR use Incognito mode (Ctrl + Shift + N)
echo 2. Start the server: python manage.py runserver
echo 3. Go to: http://127.0.0.1:8000/login/
echo 4. Login with: admin / admin123
echo.
echo ========================================
echo Starting Development Server...
echo ========================================
echo.

python manage.py runserver
