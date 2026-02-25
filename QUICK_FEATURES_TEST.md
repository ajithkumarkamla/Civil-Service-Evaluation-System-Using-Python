# Quick Features Test Guide

## 🚀 Test New Features in 5 Minutes!

### 1. Password Reset (2 minutes)

```bash
# Start server
python manage.py runserver
```

**Steps**:
1. Go to http://127.0.0.1:8000/login/
2. Click "Forgot Password?" link
3. Enter email: `admin@example.com`
4. Click "Send Reset Link"
5. **Check your console** - you'll see the reset email
6. Copy the reset URL from console
7. Paste in browser
8. Set new password
9. Login with new password

✅ **Success!** Password reset works!

---

### 2. Email Notifications (1 minute)

```bash
# Server should still be running
```

**Steps**:
1. Login as admin (admin/admin123)
2. Go to Leave Applications
3. Click "Review" on any pending leave
4. Approve or Reject it
5. **Check your console** - you'll see the notification email

✅ **Success!** Email notifications work!

---

### 3. Data Backup (2 minutes)

```bash
# Stop server (Ctrl+C)
# Run backup command
python manage.py backup_database
```

**Expected Output**:
```
Creating database backup...
✓ Database backup created: backups\db_backup_20260217_120000.json
Creating media files backup...
✓ Media files backup created: backups\media_backup_20260217_120000
✓ Backup completed successfully!
Backup location: D:\...\backups
```

**Check Files**:
```bash
dir backups
```

You should see:
- `db_backup_*.json`
- `media_backup_*/`
- `backup_info_*.txt`

✅ **Success!** Backup system works!

---

## 📧 For Production (Gmail Setup)

### Enable Gmail SMTP:

1. **Get App Password**:
   - Go to https://myaccount.google.com/security
   - Enable 2-Step Verification
   - Go to App passwords
   - Generate password for "Mail"
   - Copy the 16-character password

2. **Update settings.py**:
```python
# Change from console to SMTP
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-16-char-app-password'
DEFAULT_FROM_EMAIL = 'Civil Service System <your-email@gmail.com>'
```

3. **Test**:
```bash
python manage.py runserver
# Approve a leave - email will go to actual inbox!
```

---

## 🔄 Schedule Daily Backups (Windows)

### Quick Setup:

1. Create `backup.bat`:
```batch
@echo off
cd "D:\COLLEGE PROJECT\Civil Service Evaluation System Using Python"
python manage.py backup_database
```

2. **Schedule in Task Scheduler**:
   - Open Task Scheduler
   - Create Basic Task
   - Name: "Daily Backup"
   - Trigger: Daily at 2:00 AM
   - Action: Start `backup.bat`

✅ **Done!** Automatic daily backups!

---

## ✅ All Features Working!

You now have:
- 🔐 Password Reset
- 📧 Email Notifications
- 💾 Data Backup

**Everything is ready to use!** 🎉

---
**Quick Test** | **Feb 17, 2026**
