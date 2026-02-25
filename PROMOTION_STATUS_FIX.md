# Promotion Status Field Fix

## ✅ Issue Resolved

Fixed `FieldError` in admin dashboard related to Promotion model.

## The Error

```
django.core.exceptions.FieldError: Cannot resolve keyword 'status' into field. 
Choices are: civil_servant, civil_servant_id, created_at, current_designation, 
eligibility_score, id, is_eligible, promotion_date, proposed_designation, remarks
```

## Root Cause

The admin dashboard was trying to filter `Promotion` objects by a `status` field that doesn't exist in the model.

### Promotion Model Fields
```python
class Promotion(models.Model):
    civil_servant = models.ForeignKey(CivilServant, on_delete=models.CASCADE)
    current_designation = models.CharField(max_length=200)
    proposed_designation = models.CharField(max_length=200)
    eligibility_score = models.FloatField()
    is_eligible = models.BooleanField(default=False)  # ← Use this
    promotion_date = models.DateField(null=True, blank=True)  # ← And this
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
```

**Note**: There is NO `status` field!

## The Fix

Changed the filter from using non-existent `status` field to using the actual fields:

### Before (Incorrect)
```python
# Active promotions
active_promotions = Promotion.objects.filter(
    status='pending'  # ❌ This field doesn't exist!
).count()
```

### After (Correct)
```python
# Active promotions (eligible but not yet promoted)
active_promotions = Promotion.objects.filter(
    is_eligible=True,           # ✅ Employee is eligible
    promotion_date__isnull=True # ✅ Not yet promoted
).count()
```

## Logic Explanation

### What "Active Promotions" Means
An active promotion is one where:
1. The employee is eligible for promotion (`is_eligible=True`)
2. The promotion hasn't been processed yet (`promotion_date__isnull=True`)

### Promotion States

**Eligible but Not Promoted** (Active):
```python
is_eligible=True
promotion_date=None
```

**Eligible and Promoted** (Completed):
```python
is_eligible=True
promotion_date=2026-02-17
```

**Not Eligible** (Inactive):
```python
is_eligible=False
promotion_date=None
```

## File Changed

### evaluation/views.py
**Function**: `admin_dashboard`
**Line**: ~124

```python
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    # ... other code ...
    
    # Active promotions (eligible but not yet promoted)
    active_promotions = Promotion.objects.filter(
        is_eligible=True,
        promotion_date__isnull=True
    ).count()
    
    # ... rest of code ...
```

## Testing

### Before Fix
```bash
# Admin dashboard crashed
GET / HTTP/1.1" 500
FieldError: Cannot resolve keyword 'status' into field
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

## Related Models

### Models WITH status field:
- `Complaint` - has `status` (pending, in_progress, resolved)
- `LeaveApplication` - has `status` (pending, approved, rejected)

### Models WITHOUT status field:
- `Promotion` - uses `is_eligible` and `promotion_date` instead
- `Attendance` - uses `status` but for attendance type (present, absent, leave)
- `Performance` - no status field

## Prevention

### Best Practice
Always check the model definition before filtering:

```python
# 1. Check model fields
python manage.py shell
>>> from evaluation.models import Promotion
>>> Promotion._meta.get_fields()

# 2. Or check models.py directly
# 3. Or use Django admin to see available fields
```

### Common Mistake
Assuming all models have a `status` field when they don't.

## Impact

### What Was Broken
- Admin dashboard crashed on load
- Admin couldn't access dashboard
- 500 error for all admin users

### What's Fixed
- Admin dashboard loads successfully
- Active promotions count displays correctly
- Shows employees eligible but not yet promoted

## Status

✅ **Fixed and Tested**

Admin dashboard now correctly counts active promotions using the proper fields.

---
**Fix Date**: February 17, 2026
**Issue**: FieldError - 'status' field doesn't exist in Promotion model
**Solution**: Use `is_eligible=True` and `promotion_date__isnull=True` instead
**Status**: Resolved
