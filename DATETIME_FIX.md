# DateTime Comparison Fix

## Issue 1: Mixed Date Types
```
TypeError: '<' not supported between instances of 'datetime.date' and 'datetime.datetime'
```

### Root Cause
Mixing `date` and `datetime` objects in the same list.

### Solution
Convert all date objects to datetime objects using `datetime.combine()`.

## Issue 2: Timezone Awareness
```
TypeError: can't compare offset-naive and offset-aware datetimes
```

### Root Cause
Django's `DateTimeField` stores timezone-aware datetime objects (with timezone info), while `datetime.combine()` creates timezone-naive datetime objects (without timezone info). Python cannot compare these two types.

### Solution
Convert all datetime objects to timezone-naive using Django's `timezone.make_naive()`:

```python
from django.utils import timezone

# Make timezone-naive for consistent comparison
if timezone.is_aware(datetime_obj):
    datetime_obj = timezone.make_naive(datetime_obj)
```

## Technical Details

### The Problem
```python
# Attendance date converted to naive datetime
att_datetime = datetime.combine(att.date, datetime.min.time())
# Result: datetime(2026, 2, 17, 0, 0, 0) - NAIVE

# Performance created_at is timezone-aware
perf.created_at = datetime(2026, 2, 17, 10, 30, 0, tzinfo=UTC)
# Result: datetime(2026, 2, 17, 10, 30, 0, tzinfo=UTC) - AWARE

# Sorting fails
recent_activities.sort(key=lambda x: x['time'], reverse=True)
# TypeError: can't compare offset-naive and offset-aware datetimes
```

### The Fix
```python
from django.utils import timezone

# Convert attendance date to naive datetime
att_datetime = datetime.combine(att.date, datetime.min.time())
if timezone.is_aware(att_datetime):
    att_datetime = timezone.make_naive(att_datetime)

# Convert performance datetime to naive
perf_time = perf.created_at
if timezone.is_aware(perf_time):
    perf_time = timezone.make_naive(perf_time)

# Now both are naive datetime objects and can be compared
att_datetime < perf_time  # Works!
```

## Code Changes

### File: `evaluation/views.py`

**Line ~330-360** (civil_servant_dashboard function)

```python
# Recent activities (last 5)
recent_activities = []

# Recent attendance
recent_att = Attendance.objects.filter(civil_servant=civil_servant).order_by('-date')[:3]
for att in recent_att:
    # Convert date to naive datetime for consistent sorting
    from django.utils import timezone
    att_datetime = datetime.combine(att.date, datetime.min.time())
    # Make timezone-naive if needed
    if timezone.is_aware(att_datetime):
        att_datetime = timezone.make_naive(att_datetime)
    recent_activities.append({
        'icon': 'bi-calendar-check' if att.status == 'present' else 'bi-calendar-x',
        'action': f'Marked {att.get_status_display()} on {att.date}',
        'time': att_datetime,
        'color': 'success' if att.status == 'present' else 'danger'
    })

# Recent performance
recent_perfs = Performance.objects.filter(civil_servant=civil_servant).order_by('-created_at')[:2]
for perf in recent_perfs:
    from django.utils import timezone
    # Make timezone-naive for consistent comparison
    perf_time = perf.created_at
    if timezone.is_aware(perf_time):
        perf_time = timezone.make_naive(perf_time)
    recent_activities.append({
        'icon': 'bi-star-fill',
        'action': f'Performance rating: {perf.rating}/10',
        'time': perf_time,
        'color': 'info'
    })

# Sort by time (now all naive datetime objects)
recent_activities.sort(key=lambda x: x['time'], reverse=True)
recent_activities = recent_activities[:5]
```

## Understanding Timezone Awareness

### Naive vs Aware Datetimes

**Naive DateTime** (no timezone info):
```python
datetime(2026, 2, 17, 10, 30, 0)
# Just date and time, no timezone
```

**Aware DateTime** (with timezone info):
```python
datetime(2026, 2, 17, 10, 30, 0, tzinfo=UTC)
# Date, time, AND timezone
```

### Django's Behavior

When `USE_TZ = True` in settings.py:
- Django stores all DateTimeField values as timezone-aware (UTC)
- DateField values are just dates (no time or timezone)

### Conversion Functions

```python
from django.utils import timezone

# Check if datetime is aware
timezone.is_aware(dt)  # Returns True/False

# Make aware (add timezone)
timezone.make_aware(dt)

# Make naive (remove timezone)
timezone.make_naive(dt)
```

## Testing

### Before Fix
```bash
# Error when accessing employee dashboard
GET / HTTP/1.1" 500
TypeError: can't compare offset-naive and offset-aware datetimes
```

### After Fix
```bash
# Dashboard loads successfully
GET / HTTP/1.1" 200
```

## Impact

### Affected Feature
- Employee Dashboard → Recent Activities section

### What Was Broken
- Dashboard crashed with 500 error
- Employee couldn't view dashboard
- Recent activities couldn't be sorted

### What's Fixed
- Dashboard loads successfully
- Recent activities display correctly
- Activities sorted by time (newest first)
- All datetime comparisons work properly

## Prevention

### Best Practices
1. **Consistent Timezone Handling**: Always use either naive or aware datetimes, not both
2. **Use Django's Utilities**: Use `timezone.make_naive()` and `timezone.make_aware()`
3. **Check Awareness**: Use `timezone.is_aware()` before comparing
4. **Testing**: Test with real database data that includes DateTimeField values

### Code Pattern
```python
from django.utils import timezone
from datetime import datetime

# Good: Ensure all datetimes are naive
def normalize_datetime(dt):
    if timezone.is_aware(dt):
        return timezone.make_naive(dt)
    return dt

# Use it
dt1 = normalize_datetime(some_datetime)
dt2 = normalize_datetime(another_datetime)

# Now can safely compare
if dt1 < dt2:
    # Works!
```

## Related Django Settings

### settings.py
```python
# Enable timezone support
USE_TZ = True

# Default timezone
TIME_ZONE = 'UTC'
```

When `USE_TZ = True`:
- All DateTimeField values stored as UTC
- Django converts to local timezone for display
- Comparisons must use consistent timezone awareness

## Status

✅ **Fixed and Tested**

Both datetime comparison issues are now resolved:
1. ✅ Date vs DateTime - Fixed by converting to datetime
2. ✅ Naive vs Aware - Fixed by making all naive

The employee dashboard now loads successfully with properly sorted recent activities.

---
**Fix Date**: February 17, 2026
**Issues**: 
1. TypeError in date/datetime comparison
2. TypeError in naive/aware datetime comparison
**Solution**: Convert all to naive datetime objects
**Status**: Resolved
