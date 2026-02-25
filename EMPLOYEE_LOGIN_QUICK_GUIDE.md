# Employee ID Login - Quick Guide

## 🎯 How to Login as Employee

### Step 1: Go to Login Page
```
http://127.0.0.1:8000/login/
```

### Step 2: Enter Your Employee ID
```
Username: CS001
Password: CS001
```

### Step 3: Click Login

### Step 4: View Your Dashboard
You'll see:
- Your name and photo
- Department and designation
- Attendance records
- Performance scores
- Promotion eligibility
- Leave applications
- Complaints

---

## 📋 Available Employee IDs

You can login with any of these:

| Employee ID | Name | Department |
|-------------|------|------------|
| CS001 | Employee 1 | IT |
| CS002 | Employee 2 | HR |
| CS003 | Employee 3 | Finance |
| CS004 | Employee 4 | Operations |
| CS005 | Employee 5 | IT |
| CS006 | Employee 6 | HR |
| CS007 | Employee 7 | Finance |
| CS008 | Employee 8 | Operations |
| CS009 | Employee 9 | IT |
| CS010 | Employee 10 | HR |

**Login Format**: Use Employee ID for both username and password

---

## 🔐 Login Methods

### Method 1: Employee ID (NEW - Recommended)
```
Username: CS001
Password: CS001
```

### Method 2: Admin
```
Username: admin
Password: admin123
```

---

## ✅ What You'll See After Login

### Employee Dashboard Includes:

1. **Personal Information**
   - Employee ID
   - Full Name
   - Department
   - Designation
   - Contact Details

2. **Attendance Summary**
   - Days present (last 30 days)
   - Days absent
   - Attendance percentage

3. **Performance Scores**
   - Latest rating
   - Evaluation period
   - Comments

4. **Promotion Status**
   - Eligibility
   - Years of service
   - Required criteria

5. **Leave Applications**
   - Pending leaves
   - Approved leaves
   - Apply for new leave

6. **Complaints**
   - Filed complaints
   - Status tracking

---

## 🚀 Quick Test

1. Open: http://127.0.0.1:8000/login/
2. Enter: CS001 / CS001
3. Click Login
4. See your personalized dashboard!

---

## 💡 Tips

- Employee ID is case-insensitive (CS001 = cs001)
- First-time login uses Employee ID as password
- You can change your password later
- All your data loads automatically

---

## 🔧 Setup (For Admins)

To enable Employee ID login for all employees:

```bash
python manage.py set_employee_passwords
```

This sets each employee's password to their Employee ID.

---

## 📞 Support

**Can't login?**
- Verify your Employee ID is correct
- Check caps lock is off
- Contact admin if issues persist

**Forgot password?**
- Use Employee ID as password (first time)
- Contact admin to reset

---

**Status**: ✅ Ready to Use  
**Date**: February 17, 2026  

**Login now with your Employee ID!** 🎉
