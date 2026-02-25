from django.contrib import admin
from .models import Department, CivilServant, EvaluationCriteria, Attendance, Performance, Complaint, Promotion, LeaveApplication, SalaryStructure, Payroll, PayrollHistory

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'parent_department', 'get_sub_departments_count', 'created_at']
    list_filter = ['parent_department']
    search_fields = ['name', 'code']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'code', 'description')
        }),
        ('Hierarchy', {
            'fields': ('parent_department',),
            'description': 'Select a parent department to make this a sub-department'
        }),
    )
    
    def get_sub_departments_count(self, obj):
        count = obj.sub_departments.count()
        if count > 0:
            return f"{count} sub-dept(s)"
        return "-"
    get_sub_departments_count.short_description = 'Sub-Departments'

@admin.register(CivilServant)
class CivilServantAdmin(admin.ModelAdmin):
    list_display = ['employee_id', 'user', 'department', 'designation', 'joining_date', 'is_active']
    list_filter = ['department', 'is_active', 'joining_date']
    search_fields = ['employee_id', 'user__username', 'user__first_name', 'user__last_name']

@admin.register(EvaluationCriteria)
class EvaluationCriteriaAdmin(admin.ModelAdmin):
    list_display = ['name', 'attendance_weight', 'performance_weight', 'complaint_weight', 'is_active']
    list_filter = ['is_active']

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['civil_servant', 'date', 'status', 'created_at']
    list_filter = ['status', 'date']
    search_fields = ['civil_servant__employee_id']
    date_hierarchy = 'date'

@admin.register(Performance)
class PerformanceAdmin(admin.ModelAdmin):
    list_display = ['civil_servant', 'rating', 'evaluation_period_start', 'evaluation_period_end', 'evaluated_by']
    list_filter = ['rating', 'evaluation_period_start']
    search_fields = ['civil_servant__employee_id']

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ['complaint_id', 'civil_servant', 'complainant_name', 'status', 'filed_date']
    list_filter = ['status', 'filed_date']
    search_fields = ['complaint_id', 'civil_servant__employee_id', 'complainant_name']

@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = ['civil_servant', 'current_designation', 'proposed_designation', 'eligibility_score', 'is_eligible']
    list_filter = ['is_eligible', 'promotion_date']
    search_fields = ['civil_servant__employee_id']


@admin.register(LeaveApplication)
class LeaveApplicationAdmin(admin.ModelAdmin):
    list_display = ['civil_servant', 'leave_type', 'start_date', 'end_date', 'total_days', 'status', 'applied_date']
    list_filter = ['status', 'leave_type', 'applied_date']
    search_fields = ['civil_servant__employee_id', 'civil_servant__user__first_name', 'civil_servant__user__last_name']
    readonly_fields = ['applied_date', 'total_days']


# Payroll Admin
@admin.register(SalaryStructure)
class SalaryStructureAdmin(admin.ModelAdmin):
    list_display = ['designation', 'basic_salary', 'get_gross_salary', 'per_day_deduction', 'is_active']
    list_filter = ['is_active', 'performance_bonus_enabled']
    search_fields = ['designation']
    fieldsets = (
        ('Basic Information', {
            'fields': ('designation', 'is_active')
        }),
        ('Salary Components', {
            'fields': ('basic_salary', 'hra', 'da', 'ta', 'medical_allowance', 'other_allowances')
        }),
        ('Deductions', {
            'fields': ('pf_percentage', 'tax_percentage', 'per_day_deduction')
        }),
        ('Performance Bonus', {
            'fields': ('performance_bonus_enabled', 'bonus_percentage')
        }),
    )
    
    def get_gross_salary(self, obj):
        return f"₹{obj.get_gross_salary():,.2f}"
    get_gross_salary.short_description = 'Gross Salary'

@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display = ['civil_servant', 'get_month_year', 'gross_salary', 'net_salary', 'status', 'generated_at']
    list_filter = ['status', 'month', 'year']
    search_fields = ['civil_servant__employee_id', 'civil_servant__user__first_name', 'civil_servant__user__last_name']
    readonly_fields = ['generated_at', 'processed_at', 'paid_at']
    date_hierarchy = 'generated_at'
    
    fieldsets = (
        ('Employee & Period', {
            'fields': ('civil_servant', 'month', 'year', 'status')
        }),
        ('Earnings', {
            'fields': ('basic_salary', 'hra', 'da', 'ta', 'medical_allowance', 'other_allowances', 'performance_bonus')
        }),
        ('Attendance', {
            'fields': ('total_working_days', 'days_present', 'days_absent', 'days_leave', 'attendance_deduction')
        }),
        ('Deductions', {
            'fields': ('pf_deduction', 'tax_deduction', 'other_deductions')
        }),
        ('Totals', {
            'fields': ('gross_salary', 'total_deductions', 'net_salary')
        }),
        ('Metadata', {
            'fields': ('generated_by', 'generated_at', 'processed_at', 'paid_at', 'remarks')
        }),
    )
    
    def get_month_year(self, obj):
        return f"{obj.get_month_name()} {obj.year}"
    get_month_year.short_description = 'Period'

@admin.register(PayrollHistory)
class PayrollHistoryAdmin(admin.ModelAdmin):
    list_display = ['payroll', 'action', 'changed_by', 'timestamp']
    list_filter = ['action', 'timestamp']
    search_fields = ['payroll__civil_servant__employee_id']
    readonly_fields = ['payroll', 'action', 'changed_by', 'changes', 'timestamp']
    date_hierarchy = 'timestamp'
