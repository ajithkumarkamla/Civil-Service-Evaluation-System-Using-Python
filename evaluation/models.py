from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Department(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    parent_department = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='sub_departments')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        if self.parent_department:
            return f"{self.parent_department.name} → {self.name}"
        return self.name

    def get_full_path(self):
        """Get full department path (e.g., 'HR → Recruitment')"""
        if self.parent_department:
            return f"{self.parent_department.name} → {self.name}"
        return self.name

    def is_parent(self):
        """Check if this department has sub-departments"""
        return self.sub_departments.exists()

    def get_all_employees(self):
        """Get all employees including from sub-departments"""
        from django.db.models import Q
        if self.is_parent():
            # Get employees from this department and all sub-departments
            sub_dept_ids = self.sub_departments.values_list('id', flat=True)
            return CivilServant.objects.filter(
                Q(department=self) | Q(department__id__in=sub_dept_ids)
            )
        return self.civilservant_set.all()


class CivilServant(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    employee_id = models.CharField(max_length=50, unique=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    designation = models.CharField(max_length=200)
    joining_date = models.DateField()
    phone = models.CharField(max_length=15)
    address = models.TextField()
    photo = models.ImageField(upload_to='employees/', blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.employee_id} - {self.user.get_full_name()}"

class EvaluationCriteria(models.Model):
    name = models.CharField(max_length=200)
    attendance_weight = models.FloatField(default=0.3, validators=[MinValueValidator(0), MaxValueValidator(1)])
    performance_weight = models.FloatField(default=0.5, validators=[MinValueValidator(0), MaxValueValidator(1)])
    complaint_weight = models.FloatField(default=0.2, validators=[MinValueValidator(0), MaxValueValidator(1)])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Attendance(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('leave', 'Leave'),
        ('half_day', 'Half Day'),
    ]
    
    civil_servant = models.ForeignKey(CivilServant, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['civil_servant', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.civil_servant.employee_id} - {self.date} - {self.status}"

class Performance(models.Model):
    civil_servant = models.ForeignKey(CivilServant, on_delete=models.CASCADE)
    evaluation_period_start = models.DateField()
    evaluation_period_end = models.DateField()
    rating = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(10)])
    comments = models.TextField()
    evaluated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.civil_servant.employee_id} - {self.rating}"

class Complaint(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('investigating', 'Investigating'),
        ('resolved', 'Resolved'),
        ('dismissed', 'Dismissed'),
    ]
    
    civil_servant = models.ForeignKey(CivilServant, on_delete=models.CASCADE)
    complaint_id = models.CharField(max_length=50, unique=True)
    complainant_name = models.CharField(max_length=200)
    complainant_contact = models.CharField(max_length=15)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    resolution = models.TextField(blank=True)
    filed_date = models.DateTimeField(auto_now_add=True)
    resolved_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-filed_date']

    def __str__(self):
        return f"{self.complaint_id} - {self.civil_servant.employee_id}"

class Promotion(models.Model):
    civil_servant = models.ForeignKey(CivilServant, on_delete=models.CASCADE)
    current_designation = models.CharField(max_length=200)
    proposed_designation = models.CharField(max_length=200)
    eligibility_score = models.FloatField()
    is_eligible = models.BooleanField(default=False)
    promotion_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.civil_servant.employee_id} - {self.proposed_designation}"

class LeaveApplication(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    LEAVE_TYPE_CHOICES = [
        ('casual', 'Casual Leave'),
        ('sick', 'Sick Leave'),
        ('earned', 'Earned Leave'),
        ('maternity', 'Maternity Leave'),
        ('paternity', 'Paternity Leave'),
    ]
    
    civil_servant = models.ForeignKey(CivilServant, on_delete=models.CASCADE)
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPE_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_leaves')
    remarks = models.TextField(blank=True)
    applied_date = models.DateTimeField(auto_now_add=True)
    processed_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-applied_date']

    def __str__(self):
        return f"{self.civil_servant.employee_id} - {self.leave_type} ({self.start_date} to {self.end_date})"
    
    @property
    def total_days(self):
        return (self.end_date - self.start_date).days + 1


# ========================================
# Payroll Management Models
# ========================================

class SalaryStructure(models.Model):
    """Salary structure for different designations"""
    designation = models.CharField(max_length=200, unique=True)
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)
    hra = models.DecimalField(max_digits=10, decimal_places=2, help_text="House Rent Allowance")
    da = models.DecimalField(max_digits=10, decimal_places=2, help_text="Dearness Allowance")
    ta = models.DecimalField(max_digits=10, decimal_places=2, help_text="Transport Allowance")
    medical_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    other_allowances = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Deductions
    pf_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=12.0, help_text="Provident Fund %")
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Tax %")
    
    # Performance bonus settings
    performance_bonus_enabled = models.BooleanField(default=True)
    bonus_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=10.0, help_text="Bonus % for high performers")
    
    # Attendance deduction settings
    per_day_deduction = models.DecimalField(max_digits=10, decimal_places=2, help_text="Deduction per absent day")
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-basic_salary']
        verbose_name_plural = "Salary Structures"

    def __str__(self):
        return f"{self.designation} - ₹{self.basic_salary}"
    
    def get_gross_salary(self):
        """Calculate gross salary (before deductions)"""
        return (self.basic_salary + self.hra + self.da + self.ta + 
                self.medical_allowance + self.other_allowances)
    
    def get_total_deductions(self, gross_salary):
        """Calculate total deductions"""
        pf = (gross_salary * self.pf_percentage) / 100
        tax = (gross_salary * self.tax_percentage) / 100
        return pf + tax
    
    def get_net_salary(self):
        """Calculate net salary (after deductions)"""
        gross = self.get_gross_salary()
        deductions = self.get_total_deductions(gross)
        return gross - deductions


class Payroll(models.Model):
    """Monthly payroll for employees"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('processed', 'Processed'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]
    
    civil_servant = models.ForeignKey(CivilServant, on_delete=models.CASCADE, related_name='payrolls')
    month = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)])
    year = models.IntegerField()
    
    # Salary components
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)
    hra = models.DecimalField(max_digits=10, decimal_places=2)
    da = models.DecimalField(max_digits=10, decimal_places=2)
    ta = models.DecimalField(max_digits=10, decimal_places=2)
    medical_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    other_allowances = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Performance bonus
    performance_bonus = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    performance_rating = models.FloatField(null=True, blank=True)
    
    # Attendance-based calculations
    total_working_days = models.IntegerField(default=0)
    days_present = models.IntegerField(default=0)
    days_absent = models.IntegerField(default=0)
    days_leave = models.IntegerField(default=0)
    attendance_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Deductions
    pf_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    other_deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Totals
    gross_salary = models.DecimalField(max_digits=10, decimal_places=2)
    total_deductions = models.DecimalField(max_digits=10, decimal_places=2)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Status and metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    remarks = models.TextField(blank=True)
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='generated_payrolls')
    generated_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-year', '-month']
        unique_together = ['civil_servant', 'month', 'year']
        verbose_name_plural = "Payrolls"

    def __str__(self):
        return f"{self.civil_servant.employee_id} - {self.get_month_name()} {self.year}"
    
    def get_month_name(self):
        """Get month name"""
        months = ['', 'January', 'February', 'March', 'April', 'May', 'June',
                  'July', 'August', 'September', 'October', 'November', 'December']
        return months[self.month]
    
    def calculate_totals(self):
        """Calculate gross, deductions, and net salary"""
        # Gross salary
        self.gross_salary = (
            self.basic_salary + self.hra + self.da + self.ta + 
            self.medical_allowance + self.other_allowances + self.performance_bonus
        )
        
        # Total deductions
        self.total_deductions = (
            self.pf_deduction + self.tax_deduction + 
            self.attendance_deduction + self.other_deductions
        )
        
        # Net salary
        self.net_salary = self.gross_salary - self.total_deductions
        
        return self.net_salary
    
    def get_attendance_percentage(self):
        """Calculate attendance percentage"""
        if self.total_working_days > 0:
            return (self.days_present / self.total_working_days) * 100
        return 0


class PayrollHistory(models.Model):
    """Track all changes to payroll"""
    payroll = models.ForeignKey(Payroll, on_delete=models.CASCADE, related_name='history')
    action = models.CharField(max_length=50)  # created, updated, processed, paid, cancelled
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    changes = models.JSONField(default=dict, blank=True)
    remarks = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = "Payroll History"

    def __str__(self):
        return f"{self.payroll} - {self.action} at {self.timestamp}"
