# Civil Service Evaluation System - User Guide

## Overview
The Civil Service Evaluation System automates performance evaluation, attendance tracking, complaint management, and promotion eligibility assessment for government employees.

## System Features

### 1. Admin Module
Administrators can:
- Manage departments and employees
- View comprehensive analytics dashboard
- Configure evaluation criteria and weights
- Review all attendance, performance, and complaint records
- Generate reports

### 2. Civil Servant Module
Employees can:
- View personal profile and information
- Check performance ratings and evaluation scores
- View attendance records
- Check promotion eligibility
- View complaints filed against them

### 3. Attendance Management
- Record daily attendance (Present, Absent, Leave, Half Day)
- Generate attendance reports
- Calculate attendance percentage
- Track leave records

### 4. Performance Evaluation
- Rate employees on a scale of 0-10
- Add evaluation comments
- Track evaluation history
- Calculate average performance scores

### 5. Complaint Management
- Register public complaints
- Track complaint status (Pending, Investigating, Resolved, Dismissed)
- Maintain complainant information
- Record resolution details

### 6. Promotion Assessment
- Automatic eligibility calculation
- Check years of service requirement
- Evaluate based on performance score
- Generate promotion reports

## Evaluation Score Calculation

The system uses a weighted formula:

```
Final Score = w1×Attendance + w2×Performance - w3×Complaints
```

Default weights:
- w1 (Attendance Weight) = 0.3
- w2 (Performance Weight) = 0.5
- w3 (Complaint Weight) = 0.2

### Score Components:

1. **Attendance Score**: Percentage of present days
   - Present = 1.0
   - Half Day = 0.5
   - Absent/Leave = 0.0

2. **Performance Score**: Average rating normalized to 100
   - Based on evaluations (0-10 scale)
   - Converted to percentage

3. **Complaint Score**: Normalized complaint count
   - 0 complaints = 0
   - 10+ complaints = 100
   - Subtracted from final score

## Promotion Eligibility

Requirements:
- Minimum 3 years of service
- Minimum evaluation score of 70/100

## User Workflows

### Admin Workflow

1. **Login** → Admin Dashboard
2. **View Analytics** → Total employees, departments, pending complaints
3. **Manage Employees** → Add/Edit employee records
4. **Record Attendance** → Mark daily attendance
5. **Evaluate Performance** → Add performance ratings
6. **Review Complaints** → Update complaint status
7. **Check Promotions** → View eligible employees

### Employee Workflow

1. **Login** → Personal Dashboard
2. **View Profile** → Check personal information
3. **Check Score** → View evaluation breakdown
4. **Review Attendance** → See attendance records
5. **Check Eligibility** → View promotion status
6. **View Complaints** → See filed complaints

## Admin Panel Access

URL: http://127.0.0.1:8000/admin/

Features:
- Full CRUD operations on all models
- Bulk actions
- Advanced filtering and search
- Data export capabilities

## Reports and Analytics

The system provides:
- Attendance distribution charts
- Performance rating histograms
- Department-wise employee distribution
- Complaint trend analysis
- Summary statistics

## Best Practices

1. **Regular Data Entry**: Update attendance daily
2. **Periodic Evaluations**: Conduct performance reviews quarterly
3. **Prompt Complaint Resolution**: Address complaints quickly
4. **Backup Data**: Regular database backups
5. **Review Criteria**: Adjust evaluation weights as needed

## Security Features

- Role-based access control
- Password authentication
- Session management
- CSRF protection
- SQL injection prevention

## Support and Maintenance

For issues or questions:
1. Check the INSTALLATION.md guide
2. Review error logs
3. Verify database connectivity
4. Ensure all dependencies are installed
