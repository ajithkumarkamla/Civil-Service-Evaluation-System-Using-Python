# Payroll System - Quick Start Guide

## 🚀 5-Minute Setup

### 1. Create Salary Structures (2 minutes)

**Option A: Using Django Shell**
```bash
python manage.py shell
```

```python
from evaluation.models import SalaryStructure
from decimal import Decimal

# Senior Officer
SalaryStructure.objects.create(
    designation='Senior Officer',
    basic_salary=Decimal('50000.00'),
    hra=Decimal('15000.00'),
    da=Decimal('10000.00'),
    ta=Decimal('5000.00'),
    medical_allowance=Decimal('2000.00'),
    other_allowances=Decimal('3000.00'),
    pf_percentage=Decimal('12.00'),
    tax_percentage=Decimal('5.00'),
    performance_bonus_enabled=True,
    bonus_percentage=Decimal('10.00'),
    per_day_deduction=Decimal('2000.00')
)

# Officer
SalaryStructure.objects.create(
    designation='Officer',
    basic_salary=Decimal('40000.00'),
    hra=Decimal('12000.00'),
    da=Decimal('8000.00'),
    ta=Decimal('4000.00'),
    medical_allowance=Decimal('1500.00'),
    other_allowances=Decimal('2500.00'),
    pf_percentage=Decimal('12.00'),
    tax_percentage=Decimal('5.00'),
    performance_bonus_enabled=True,
    bonus_percentage=Decimal('10.00'),
    per_day_deduction=Decimal('1500.00')
)

# Clerk
SalaryStructure.objects.create(
    designation='Clerk',
    basic_salary=Decimal('30000.00'),
    hra=Decimal('9000.00'),
    da=Decimal('6000.00'),
    ta=Decimal('3000.00'),
    medical_allowance=Decimal('1000.00'),
    other_allowances=Decimal('2000.00'),
    pf_percentage=Decimal('12.00'),
    tax_percentage=Decimal('5.00'),
    performance_bonus_enabled=True,
    bonus_percentage=Decimal('10.00'),
    per_day_deduction=Decimal('1000.00')
)
```

**Option B: Using Web Interface**
```
1. Login as admin
2. Go to: http://localhost:8000/salary-structure/
3. Click "Add New Structure"
4. Fill form and save
```

### 2. Generate Payroll (1 minute)

**Web Interface:**
```
1. Go to: http://localhost:8000/payroll/generate/
2. Select Month: December
3. Select Year: 2024
4. Click "Generate Payroll"
5. ✅ Done!
```

### 3. View & Download (1 minute)

**Admin:**
```
1. Go to: http://localhost:8000/payroll/
2. Click "View" on any payroll
3. Click "Download PDF"
4. ✅ PDF downloaded!
```

**Employee:**
```
1. Login as employee (e.g., CS001)
2. Go to: http://localhost:8000/my-payslips/
3. Click "PDF" to download
4. ✅ Done!
```

### 4. Process & Mark Paid (1 minute)

```
1. Open payroll details
2. Click "Mark as Processed"
3. After payment, click "Mark as Paid"
4. ✅ Complete!
```

## 📍 Important URLs

### Admin:
- `/payroll/` - List all payrolls
- `/payroll/generate/` - Generate payroll
- `/salary-structure/` - Manage salary structures

### Employee:
- `/my-payslips/` - View own payslips

## ✅ Checklist

Before generating payroll, make sure:
- [ ] Salary structures created for all designations
- [ ] Employees have attendance records
- [ ] Employees have performance evaluations
- [ ] Employee designations match salary structure designations

## 🎯 Common Tasks

### Generate Payroll for Specific Department
```
1. Go to: /payroll/generate/
2. Select month and year
3. Select department from dropdown
4. Generate
```

### Update Salary Structure
```
1. Go to: /salary-structure/
2. Click "Edit" on structure
3. Update values
4. Save
5. Future payrolls will use new values
```

### Download All Payslips
```
1. Go to: /payroll/
2. Filter by month/year
3. Click PDF on each payroll
```

## 🔧 Troubleshooting

### "No salary structure found"
- Create salary structure for that designation
- Make sure designation name matches exactly

### "Already exists"
- Payroll already generated for that month
- View existing payroll instead

### Employee can't see payslips
- Make sure payroll is generated
- Check employee is logged in correctly
- Verify employee has CivilServant profile

## 💡 Tips

1. Generate payroll at the end of each month
2. Process payrolls before payment
3. Mark as paid after payment is done
4. Keep salary structures updated
5. Download PDFs for records

## 🎉 That's It!

Your Payroll System is ready to use!

**Total Setup Time: 5 minutes**
**Total Features: 6 major features**
**Total Templates: 6 HTML pages**
**Status: 100% Complete** ✅
