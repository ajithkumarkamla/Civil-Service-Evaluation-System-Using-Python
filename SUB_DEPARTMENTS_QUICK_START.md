# Sub-Departments Feature - Quick Start Guide

## What's New?

Your Civil Service Evaluation System now supports **hierarchical departments** with sub-departments!

## Example Structure

```
Human Resources (HR)
├── Recruitment
├── Payroll
├── Training & Development
└── Employee Relations

Finance (FIN)
├── Accounts
├── Audit
├── Budget Planning
└── Treasury

IT (IT)
├── Development
├── Support
├── Infrastructure
└── Security
```

## Quick Setup (2 Minutes)

### Step 1: Create Sample Sub-Departments
```bash
python manage.py create_subdepartments
```

This creates 18 sub-departments under your existing departments!

### Step 2: Access Department Management
```
1. Login as admin
2. Click "Departments" in sidebar
3. See hierarchical view!
```

## Features

### 1. Hierarchical View
- See parent departments with their sub-departments
- Visual tree structure
- Employee counts at each level

### 2. Create Sub-Department
```
1. Go to: Departments → Add Department
2. Fill in:
   - Name: Recruitment
   - Code: HR-REC
   - Parent Department: Human Resources
3. Save!
```

### 3. Assign Employees
```
1. Edit employee
2. Select sub-department (e.g., HR-REC)
3. Employee now belongs to sub-department!
```

### 4. View Statistics
- Direct employees (in this department only)
- Total employees (including sub-departments)
- Sub-department count

## Quick Test

### Test 1: View Hierarchy
```
1. Go to: Departments
2. See parent departments with sub-departments
3. Click on any department to see details
```

### Test 2: Create Sub-Department
```
1. Click: Add Department
2. Name: "Recruitment"
3. Code: "HR-REC"
4. Parent: "Human Resources"
5. Save
6. See it under HR in hierarchy!
```

### Test 3: Assign Employee
```
1. Go to: Employees
2. Edit any employee
3. Department dropdown now shows:
   - Human Resources
   - Human Resources → Recruitment
   - Human Resources → Payroll
   - etc.
4. Select sub-department
5. Save
```

## Commands

### Create Sample Sub-Departments:
```bash
python manage.py create_subdepartments
```

### Check Database:
```bash
python manage.py shell
```
```python
from evaluation.models import Department

# Count departments
print(f"Total: {Department.objects.count()}")
print(f"Parents: {Department.objects.filter(parent_department__isnull=True).count()}")
print(f"Sub-depts: {Department.objects.filter(parent_department__isnull=False).count()}")

# Show hierarchy
for parent in Department.objects.filter(parent_department__isnull=True):
    print(f"\n{parent.name}")
    for sub in parent.sub_departments.all():
        print(f"  → {sub.name}")
```

## URLs

### Department Management:
- List: `/departments/`
- Add: `/departments/add/`
- Detail: `/departments/<id>/`
- Edit: `/departments/<id>/edit/`
- Delete: `/departments/<id>/delete/`

## Benefits

### 1. Better Organization
- Clear structure
- Logical grouping
- Easy to navigate

### 2. Improved Reporting
- Department-wise statistics
- Hierarchical reports
- Aggregate data

### 3. Flexible Management
- Add/remove sub-departments
- Reorganize structure
- No limits

## Summary

### What You Get:
- ✅ Hierarchical department structure
- ✅ Parent and sub-departments
- ✅ Visual hierarchy display
- ✅ Employee assignment to sub-departments
- ✅ Department statistics
- ✅ Easy management interface

### How to Use:
1. Run: `python manage.py create_subdepartments`
2. Login as admin
3. Go to: Departments
4. Start managing!

**Ready to use! 🚀**
