# Field Name Fix - hire_date to joining_date

## ✅ Issue Resolved

Fixed `FieldError` caused by using wrong field name in admin dashboard.

## The Error

```
FieldError: Cannot resolve keyword 'hire_date' into field. 
Choices are: address, attendance, complaint, department, department_id, 
designation, employee_id, id, is_active, joining_date, leaveapplication, 
performance, phone, photo, promotion, user, user_id
```

## Root Cause

The admin dashboard was using `hire_date` to filter employees, but the actual field name in the `CivilServant` model is `joining_date`.

## The Fix

Changed the field name from `hire_date` to `joining_date`:

### Before (Incorrect)
```python
# New joiners this month
new_joiners = CivilServant.objects.filter(
    hire_date__month=this_month,  # ❌ Wrong field name
    hire_date__year=this_year
).count()
```

### After (Correct)
```python
# New joiners this month
new_joiners = CivilServant.objects.filter(
    joining_date__month=this_month,  # ✅ Correct field name
    joining_date__year=this_year
).count()
```

## CivilServant Model Fields

From the error message, the actual fields are:
- ✅ `joining_date` - The correct field name
- ❌ `hire_date` - Does NOT exist

## File Changed

### evaluation/views.py
**Function**: `admin_dashboard`
**Line**: ~131-133

```python
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    # ... other code ...
    
    # New joiners this month
    new_joiners = CivilServant.objects.filter(
        joining_date__month=this_month,
        joining_date__year=this_year
    ).count()
    
    # ... rest of code ...
```

## Testing

### Before Fix
```bash
# Admin dashboard crashed
GET / HTTP/1.1" 500
FieldError: Cannot resolve keyword 'hire_date' into field
```

### After Fix
```bash
# Admin dashboard loads successfully
GET / HTTP/1.1" 200
```

## Test It

```bash
# Start server
python manage.py runserver

# Login as admin
Username: admin
Password: admin123

# Dashboard should load without errors
```

## What This Counts

The "New Joiners This Month" statistic shows employees whose `joining_date` is in the current month and year.

Example:
- Current date: February 17, 2026
- Counts employees with joining_date in February 2026

## Related Fields

### Date Fields in CivilServant Model:
- `joining_date` - When employee joined (DateField)

### Date Fields in Other Models:
- `Attendance.date` - Attendance date
- `Performance.created_at` - Performance review date
- `Promotion.promotion_date` - Promotion date
- `LeaveApplication.start_date` - Leave start date
- `Complaint.filed_date` - Complaint filed date

## Prevention

### Best Practice
Always verify field names before using them:

```python
# Method 1: Check in Django shell
python manage.py shell
>>> from evaluation.models import CivilServant
>>> [f.name for f in CivilServant._meta.get_fields()]

# Method 2: Check models.py directly
# Method 3: Check Django admin interface
```

### Common Mistakes
- Using `hire_date` instead of `joining_date`
- Using `created` instead of `created_at`
- Using `date` instead of `filed_date` or `applied_date`

## Impact

### What Was Broken
- Admin dashboard crashed on load
- Admin couldn't see dashboard
- New joiners count couldn't be calculated

### What's Fixed
- Admin dashboard loads successfully
- New joiners count displays correctly
- Shows employees who joined this month

## All Fixed Issues Summary

1. ✅ **Promotion status field** - Changed from `status='pending'` to `is_eligible=True, promotion_date__isnull=True`
2. ✅ **Hire date field** - Changed from `hire_date` to `joining_date`

## Status

✅ **Fixed and Tested**

Admin dashboard now correctly counts new joiners using the proper field name.

---
**Fix Date**: February 17, 2026
**Issue**: FieldError - 'hire_date' field doesn't exist, should be 'joining_date'
**Solution**: Changed field name to `joining_date`
**Status**: Resolved
