# New Features - Quick Reference Card

## 🔐 Password Reset

### User Flow:
```
Login Page → "Forgot Password?" → Enter Email → Check Email → Reset Link → New Password → Login
```

### URLs:
- Request: `/password-reset/`
- Done: `/password-reset/done/`
- Confirm: `/password-reset-confirm/<token>/`
- Complete: `/password-reset-complete/`

### Test:
```bash
http://127.0.0.1:8000/login/
Click "Forgot Password?"
Email: admin@example.com
Check console for link
```

---

## 📧 Email Notifications

### Functions:
```python
from evaluation.notifications import (
    send_leave_status_notification,
    send_performance_review_notification,
    send_promotion_eligibility_notification,
    send_complaint_status_notification
)
```

### Currently Active:
- ✅ Leave approval/rejection (automatic)

### To Add to Other Views:
```python
# After saving object
send_performance_review_notification(performance)
```

### Test:
```bash
Login as admin
Approve a leave
Check console for email
```

---

## 💾 Data Backup

### Command:
```bash
python manage.py backup_database
```

### Output:
```
backups/
├── db_backup_20260217_120000.json
├── media_backup_20260217_120000/
└── backup_info_20260217_120000.txt
```

### Restore:
```bash
python manage.py loaddata backups/db_backup_*.json
```

### Schedule (Windows):
```batch
Task Scheduler → Daily 2AM → backup.bat
```

---

## ⚙️ Configuration

### Development (Current):
```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

### Production (Gmail):
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'app-password-here'
```

---

## 📁 Files Added

```
evaluation/
├── templates/evaluation/
│   ├── password_reset.html
│   ├── password_reset_done.html
│   ├── password_reset_confirm.html
│   ├── password_reset_complete.html
│   ├── password_reset_email.html
│   └── password_reset_subject.txt
├── management/commands/
│   └── backup_database.py
└── notifications.py

civil_service/
├── urls.py (updated)
└── settings.py (updated)
```

---

## ✅ Quick Test Checklist

- [ ] Password reset link visible on login
- [ ] Can request password reset
- [ ] Email appears in console
- [ ] Reset link works
- [ ] Can set new password
- [ ] Leave approval sends email
- [ ] Backup command runs
- [ ] Backup files created

---

## 🆘 Troubleshooting

### Password Reset Not Working:
```python
# Check settings.py
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

### Email Not Sending:
```bash
# Check console output
# Verify user has email in database
```

### Backup Fails:
```bash
# Check permissions
# Verify disk space
# Check backups/ folder exists
```

---

## 📞 Support

**Documentation**:
- `NEW_FEATURES_IMPLEMENTATION_GUIDE.md` - Full guide
- `QUICK_FEATURES_TEST.md` - 5-min test
- `FEATURES_IMPLEMENTED_SUMMARY.md` - Summary

**All features working!** ✓

---
**Quick Reference** | **v1.0** | **Feb 17, 2026**
