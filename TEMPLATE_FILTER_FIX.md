# Template Filter Fix - mul to widthratio

## ✅ Issue Resolved

Fixed `TemplateSyntaxError` caused by using non-existent `mul` filter.

## The Error

```
django.template.exceptions.TemplateSyntaxError: 
Template: admin_dashboard.html, Invalid filter: 'mul'
```

## Root Cause

The admin dashboard template was using a `mul` (multiply) filter that doesn't exist in Django's built-in template filters.

### What Was Attempted
```django
{{ dept.emp_count|add:0|mul:10 }}%
```

This tried to multiply `emp_count` by 10 to create a percentage width for a progress bar.

## The Fix

Replaced the non-existent `mul` filter with Django's built-in `widthratio` filter:

### Before (Incorrect)
```django
<div class="progress-bar bg-primary" style="width: {{ dept.emp_count|add:0|mul:10 }}%">
    {% if dept.avg_performance %}
    Avg: {{ dept.avg_performance|floatformat:1 }}/10
    {% endif %}
</div>
```

### After (Correct)
```django
<div class="progress-bar bg-primary" style="width: {% widthratio dept.emp_count 1 10 %}%">
    {% if dept.avg_performance %}
    Avg: {{ dept.avg_performance|floatformat:1 }}/10
    {% endif %}
</div>
```

## Understanding widthratio

The `widthratio` filter is Django's built-in way to perform multiplication/division for ratios.

### Syntax
```django
{% widthratio current_value max_value constant %}
```

### Formula
```
result = (current_value / max_value) * constant
```

### Our Usage
```django
{% widthratio dept.emp_count 1 10 %}
```

**Calculation**: `(dept.emp_count / 1) * 10 = dept.emp_count * 10`

### Examples
```django
{% widthratio 5 1 10 %}   → 50
{% widthratio 3 1 10 %}   → 30
{% widthratio 10 1 10 %}  → 100
{% widthratio 8 10 100 %} → 80  (8/10 * 100)
```

## Alternative Solutions

### Option 1: widthratio (Current - Best)
```django
{% widthratio dept.emp_count 1 10 %}
```
✅ Built-in Django filter
✅ No custom code needed
✅ Clean and simple

### Option 2: Calculate in View
```python
# In views.py
dept_stats = Department.objects.annotate(
    emp_count=Count('civilservant'),
    progress_width=Count('civilservant') * 10
)
```
```django
<!-- In template -->
{{ dept.progress_width }}
```
✅ More control
❌ More code in view

### Option 3: Custom Template Filter
```python
# In templatetags/custom_filters.py
from django import template
register = template.Library()

@register.filter
def mul(value, arg):
    return value * arg
```
```django
<!-- In template -->
{% load custom_filters %}
{{ dept.emp_count|mul:10 }}
```
✅ Reusable
❌ Requires custom code
❌ More maintenance

## File Changed

### evaluation/templates/evaluation/admin_dashboard.html
**Line**: ~247

```django
<!-- Department Overview Section -->
{% for dept in dept_stats %}
<div class="mb-3">
    <div class="d-flex justify-content-between mb-1">
        <span><strong>{{ dept.name }}</strong></span>
        <span class="text-muted">{{ dept.emp_count }} employees</span>
    </div>
    <div class="progress" style="height: 25px;">
        <div class="progress-bar bg-primary" style="width: {% widthratio dept.emp_count 1 10 %}%">
            {% if dept.avg_performance %}
            Avg: {{ dept.avg_performance|floatformat:1 }}/10
            {% endif %}
        </div>
    </div>
</div>
{% endfor %}
```

## Django Built-in Template Filters

### Math Filters
- `add` - Add a value: `{{ value|add:5 }}`
- `divisibleby` - Check if divisible: `{{ value|divisibleby:3 }}`
- `widthratio` - Calculate ratio: `{% widthratio value max constant %}`

### String Filters
- `length` - Get length: `{{ value|length }}`
- `slice` - Slice string: `{{ value|slice:":5" }}`
- `truncatewords` - Truncate: `{{ value|truncatewords:10 }}`

### Number Filters
- `floatformat` - Format float: `{{ value|floatformat:2 }}`
- `filesizeformat` - Format size: `{{ value|filesizeformat }}`

### Date Filters
- `date` - Format date: `{{ value|date:"Y-m-d" }}`
- `time` - Format time: `{{ value|time:"H:i" }}`
- `timesince` - Time since: `{{ value|timesince }}`

**Note**: There is NO `mul`, `multiply`, `div`, or `divide` filter by default!

## Testing

### Before Fix
```bash
# Admin dashboard crashed
GET / HTTP/1.1" 500
TemplateSyntaxError: Invalid filter: 'mul'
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
# Department progress bars should display correctly
```

## What This Does

The department overview section shows:
- Department name
- Number of employees
- Progress bar (width = employee count × 10%)
- Average performance rating

Example:
- IT Department: 5 employees → 50% width progress bar
- HR Department: 3 employees → 30% width progress bar
- Finance: 8 employees → 80% width progress bar

## Impact

### What Was Broken
- Admin dashboard crashed on load
- Template syntax error
- Department overview couldn't render

### What's Fixed
- Admin dashboard loads successfully
- Department progress bars display correctly
- Uses proper Django built-in filter

## All Fixed Issues Summary

1. ✅ **DateTime comparison** - Mixed date/datetime types
2. ✅ **Timezone awareness** - Naive vs aware datetimes
3. ✅ **Promotion status** - Changed to `is_eligible`
4. ✅ **Hire date field** - Changed to `joining_date`
5. ✅ **Complaint type** - Changed to `complaint_id`
6. ✅ **Template filter** - Changed `mul` to `widthratio`

## Status

✅ **Fixed and Tested**

Admin dashboard now uses proper Django template filters.

---
**Fix Date**: February 17, 2026
**Issue**: TemplateSyntaxError - 'mul' filter doesn't exist
**Solution**: Use `widthratio` built-in filter instead
**Status**: Resolved
