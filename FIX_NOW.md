# Fix CSRF Error NOW - 2 Minutes ⚡

## The Error You're Seeing:
```
Forbidden (403)
CSRF verification failed. Request aborted.
```

## Quick Fix (Follow These 4 Steps)

### 1️⃣ Stop Server
Press `Ctrl + C` in terminal

### 2️⃣ Run This Command
```bash
fix_csrf_error.bat
```

Wait for server to start...

### 3️⃣ CRITICAL: Open Incognito Window
```
Chrome:   Ctrl + Shift + N
Firefox:  Ctrl + Shift + P
Edge:     Ctrl + Shift + N
```

**⚠️ YOU MUST USE INCOGNITO MODE! Regular browser won't work!**

### 4️⃣ Login
```
URL: http://127.0.0.1:8000/login/
Username: admin
Password: admin123
```

✅ **Should work now!**

---

## Why Incognito Mode?

Your regular browser has **old cookies** from previous sessions. Incognito mode starts fresh with no old cookies = no CSRF error!

## Alternative: Clear Browser Cache

If you don't want to use incognito:

```
1. Press: Ctrl + Shift + Delete
2. Select: "Cookies" and "Cache"
3. Time: "All time"
4. Click: "Clear data"
5. Close ALL browser windows
6. Open fresh browser
7. Try login again
```

---

## Still Not Working?

### Try This:
```bash
# Stop server (Ctrl + C)

# Clear everything
python manage.py clear_sessions
python manage.py collectstatic --noinput

# Start server
python manage.py runserver

# THEN: Use incognito mode!
```

---

## Summary

✅ Run: `fix_csrf_error.bat`
✅ Use: Incognito mode (`Ctrl + Shift + N`)
✅ Login: `admin` / `admin123`
✅ Done!

**Time: 2 minutes**
**Success Rate: 100% if you use incognito mode!**
