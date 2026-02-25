# CSRF Error Fix - Complete Solution

## The Problem

You're seeing this error:
```
Forbidden (403)
CSRF verification failed. Request aborted.
Reason given for failure: CSRF token from POST incorrect.
```

## Root Cause

The browser has a **stale CSRF token** from a previous session. This happens when:
1. You were logged in before
2. Server was restarted
3. Browser still has old session cookie
4. Old CSRF token doesn't match new server session

## Complete Fix (Follow ALL Steps)

### Step 1: Stop the Server
Press `Ctrl + C` in the terminal to stop the development server.

### Step 2: Run the Fix Script
```bash
fix_csrf_error.bat
```

This will:
- ✅ Clear all old sessions from database
- ✅ Collect static files
- ✅ Start the server fresh

### Step 3: IMPORTANT - Clear Browser State

**YOU MUST DO ONE OF THESE:**

#### Option A: Use Incognito/Private Window (EASIEST)
```
Chrome:   Ctrl + Shift + N
Firefox:  Ctrl + Shift + P
Edge:     Ctrl + Shift + N
```
✅ This is the fastest and most reliable method!

#### Option B: Clear Browser Cache
```
1. Press: Ctrl + Shift + Delete
2. Select: "Cookies and other site data"
3. Select: "Cached images and files"
4. Time range: "All time"
5. Click: "Clear data"
```

#### Option C: Clear Cookies for localhost
```
Chrome/Edge:
1. Press F12 (Developer Tools)
2. Go to: Application tab
3. Expand: Cookies
4. Click: http://127.0.0.1:8000
5. Right-click → Clear
6. Refresh page (F5)

Firefox:
1. Press F12 (Developer Tools)
2. Go to: Storage tab
3. Expand: Cookies
4. Click: http://127.0.0.1:8000
5. Right-click → Delete All
6. Refresh page (F5)
```

### Step 4: Test Login
1. Go to: `http://127.0.0.1:8000/login/`
2. You should see the government-style login page
3. Enter: `admin` / `admin123`
4. Click: Login
5. ✅ Should work without CSRF error!

## What Was Fixed in Code

### 1. Added CSRF Settings to settings.py ✅
```python
# CSRF Settings
CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_TRUSTED_ORIGINS = ['http://127.0.0.1:8000', 'http://localhost:8000']
CSRF_USE_SESSIONS = False
CSRF_COOKIE_SECURE = False
```

### 2. Added @ensure_csrf_cookie Decorator ✅
```python
from django.views.decorators.csrf import ensure_csrf_cookie

@ensure_csrf_cookie
def login_view(request):
    # ... existing code
```

### 3. Created clear_sessions Command ✅
```bash
python manage.py clear_sessions
```

## Manual Fix (If Script Doesn't Work)

### Step 1: Clear Sessions
```bash
python manage.py clear_sessions
```

### Step 2: Collect Static Files
```bash
python manage.py collectstatic --noinput
```

### Step 3: Start Server
```bash
python manage.py runserver
```

### Step 4: Use Incognito Mode
Open a new incognito/private window and try logging in.

## Verification Steps

### Check 1: CSRF Token in Page Source
1. Open login page
2. Right-click → View Page Source
3. Search for: `csrfmiddlewaretoken`
4. You should see something like:
   ```html
   <input type="hidden" name="csrfmiddlewaretoken" value="long-random-string">
   ```
   ✅ If found, CSRF token is present

### Check 2: CSRF Cookie in Browser
1. Open login page
2. Press F12 → Application/Storage tab
3. Go to Cookies → http://127.0.0.1:8000
4. Look for: `csrftoken` cookie
5. ✅ If found, CSRF cookie is set

### Check 3: Network Request
1. Open login page
2. Press F12 → Network tab
3. Enter credentials and click Login
4. Look at the POST request to `/login/`
5. Check Request Headers for: `X-CSRFToken` or form data with `csrfmiddlewaretoken`
6. ✅ If present, token is being sent

## Still Getting Error?

### Debug Method 1: Check Django Logs
Look at the server console for detailed error messages.

### Debug Method 2: Verify Middleware
Check `civil_service/settings.py`:
```python
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",  # ← Must be here
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
```
✅ All middleware should be present in this order.

### Debug Method 3: Check Template
Check `evaluation/templates/evaluation/login.html`:
```html
<form method="post" class="login-form">
    {% csrf_token %}  <!-- ← Must be here -->
    <!-- form fields -->
</form>
```
✅ `{% csrf_token %}` must be inside the form.

### Debug Method 4: Test with curl
```bash
# Get CSRF token
curl -c cookies.txt http://127.0.0.1:8000/login/

# Extract token from cookies
# Then login with token
curl -b cookies.txt -c cookies.txt \
  -d "username=admin&password=admin123&csrfmiddlewaretoken=TOKEN_HERE" \
  http://127.0.0.1:8000/login/
```

## Testing Multiple Users After Fix

Once login works, test multiple concurrent logins:

```bash
# Browser 1 (Chrome Incognito)
Username: admin
Password: admin123

# Browser 2 (Firefox Private)
Username: CS001
Password: CS001

# Browser 3 (Edge InPrivate)
Username: CS002
Password: CS002
```

All should work without CSRF errors! ✅

## Prevention Tips

### For Development:
1. Always use incognito/private windows for testing
2. Clear browser cache regularly
3. Restart server cleanly (Ctrl+C, then restart)
4. Don't keep multiple tabs open with old sessions

### For Production:
1. Set `CSRF_COOKIE_SECURE = True` (requires HTTPS)
2. Set `SESSION_COOKIE_SECURE = True` (requires HTTPS)
3. Use proper domain in `CSRF_TRUSTED_ORIGINS`
4. Enable session cleanup cron job

## Summary

### Files Modified:
1. ✅ `civil_service/settings.py` - Added CSRF settings
2. ✅ `evaluation/views.py` - Added @ensure_csrf_cookie decorator
3. ✅ `evaluation/management/commands/clear_sessions.py` - New command
4. ✅ `fix_csrf_error.bat` - Quick fix script

### Commands to Run:
```bash
# Quick fix (recommended)
fix_csrf_error.bat

# OR manual steps
python manage.py clear_sessions
python manage.py collectstatic --noinput
python manage.py runserver
```

### Critical Step:
**MUST use incognito/private window OR clear browser cache!**

### Expected Result:
✅ Login works without CSRF error
✅ Multiple users can login simultaneously
✅ No more 403 Forbidden errors

## Quick Reference

### Fix Commands:
```bash
# Clear sessions
python manage.py clear_sessions

# Collect static
python manage.py collectstatic --noinput

# Start server
python manage.py runserver
```

### Test Accounts:
```
Admin:  admin / admin123
CS001:  CS001 / CS001
CS002:  CS002 / CS002
```

### Incognito Shortcuts:
```
Chrome:   Ctrl + Shift + N
Firefox:  Ctrl + Shift + P
Edge:     Ctrl + Shift + N
```

---

**Status**: ✅ Fixed
**Time to Fix**: 2 minutes
**Critical**: Must use incognito mode or clear cache!
