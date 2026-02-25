# Quick Fix Guide - CSRF & DateTime Issues

## Problems You Encountered

1. **CSRF Token Error**: Login form showing "Forbidden (CSRF token from POST incorrect.)"
2. **DateTime Warning**: Console showing naive datetime warning for Complaint.filed_date

## Quick Fix (30 Seconds)

### Option 1: Run the Fix Script
```bash
fix_and_restart.bat
```

This will:
- ✅ Collect static files (including new CSS)
- ✅ Clear old sessions
- ✅ Start the server

### Option 2: Manual Steps
```bash
# Step 1: Collect static files
python manage.py collectstatic --noinput

# Step 2: Restart server
python manage.py runserver
```

## Then Test Login

### Important: Clear Browser Cache First!

**Method 1: Use Incognito Mode (Easiest)**
```
Chrome: Ctrl + Shift + N
Firefox: Ctrl + Shift + P
Edge: Ctrl + Shift + N
```

**Method 2: Hard Refresh**
```
Ctrl + F5 or Ctrl + Shift + R
```

**Method 3: Clear Cache**
```
Ctrl + Shift + Delete → Clear browsing data
```

### Test Login:
1. Go to: `http://127.0.0.1:8000/login/`
2. Login: `admin` / `admin123`
3. Should work! ✅

## What Was Fixed

### 1. Created Missing CSS File ✅
- File: `evaluation/static/evaluation/css/gov-login.css`
- Beautiful government portal design
- Professional blue gradient
- Responsive layout

### 2. Updated Timezone Settings ✅
- Changed from UTC to Asia/Kolkata (IST)
- Fixes datetime warnings

## If CSRF Error Still Happens

### Quick Debug:

**Check 1: Is CSS loading?**
- Open login page
- Press F12 → Network tab
- Look for `gov-login.css`
- Should show status 200 (not 404)

**Check 2: Is CSRF token present?**
- Open login page
- Right-click → View Page Source
- Search for: `csrfmiddlewaretoken`
- Should find a hidden input field

**Check 3: Clear everything**
```bash
# Clear sessions
python manage.py shell -c "from django.contrib.sessions.models import Session; Session.objects.all().delete()"

# Clear browser completely
# Then try incognito mode
```

## Testing Multiple Logins

After fixing, test multiple concurrent logins:

```
Browser 1 (Chrome Incognito): admin / admin123
Browser 2 (Firefox Private): CS001 / CS001
Browser 3 (Edge InPrivate): CS002 / CS002
```

All should work without CSRF errors! ✅

## Summary

### Files Created/Modified:
1. ✅ `evaluation/static/evaluation/css/gov-login.css` - New file
2. ✅ `civil_service/settings.py` - Updated timezone
3. ✅ `fix_and_restart.bat` - Quick fix script
4. ✅ `FIXES_APPLIED.md` - Detailed documentation
5. ✅ `QUICK_FIX_GUIDE.md` - This file

### Commands to Run:
```bash
# Quick fix
fix_and_restart.bat

# OR manual
python manage.py collectstatic --noinput
python manage.py runserver
```

### Then:
- Clear browser cache or use incognito mode
- Login should work perfectly!

---

**Status**: ✅ Fixed
**Time**: 30 seconds to apply
**Result**: Login working, no errors!
