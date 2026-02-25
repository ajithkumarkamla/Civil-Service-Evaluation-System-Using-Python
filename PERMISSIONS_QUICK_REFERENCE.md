# Permissions Quick Reference

## Employee Dashboard - What's Removed ✓

### ❌ Removed Buttons (Employees Cannot See):
1. Add Attendance
2. Add Evaluation
3. Export to Excel (Attendance)
4. Export to Excel (Performance)
5. Edit (any record)
6. Delete (any record)
7. Search other employees

### ✅ What Employees CAN Do:
1. View own attendance
2. View own performance
3. View own complaints
4. View own leaves
5. Apply for leave
6. Filter own data
7. View own dashboard
8. View own profile

## Quick Test

### Test as Employee (CS001):
```bash
# Login
Username: CS001
Password: CS001

# Check these pages:
- Attendance List → No Add/Edit/Delete/Export buttons
- Performance List → No Add/Edit/Delete/Export buttons
- Complaints → View only
- Leaves → Can apply, cannot approve
```

### Test as Admin:
```bash
# Login
Username: admin
Password: admin123

# Check these pages:
- Attendance List → All buttons visible
- Performance List → All buttons visible
- Complaints → Can add/edit/delete
- Leaves → Can approve/reject
```

## Files Changed

```
✓ evaluation/templates/evaluation/attendance_list.html
✓ evaluation/templates/evaluation/performance_list.html
✓ evaluation/templates/evaluation/complaint_list.html (already correct)
✓ evaluation/templates/evaluation/leave_list.html (already correct)
```

## Status: ✅ Complete

All admin-only buttons successfully removed from employee views.

---
**Quick Reference** | **Feb 17, 2026**
