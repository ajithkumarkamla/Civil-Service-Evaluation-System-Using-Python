"""
Payroll Utility Functions
Handles salary calculations, attendance-based deductions, and performance bonuses
"""

from django.db.models import Avg, Count, Q
from datetime import datetime, timedelta
from decimal import Decimal
from .models import Payroll, SalaryStructure, Attendance, Performance, CivilServant, PayrollHistory
from django.utils import timezone
import calendar


def get_salary_structure(designation):
    """Get salary structure for a designation"""
    try:
        return SalaryStructure.objects.get(designation=designation, is_active=True)
    except SalaryStructure.DoesNotExist:
        return None


def calculate_working_days(month, year):
    """Calculate total working days in a month (excluding Sundays)"""
    total_days = calendar.monthrange(year, month)[1]
    working_days = 0
    
    for day in range(1, total_days + 1):
        date = datetime(year, month, day)
        # Exclude Sundays (weekday() returns 6 for Sunday)
        if date.weekday() != 6:
            working_days += 1
    
    return working_days


def get_attendance_data(civil_servant, month, year):
    """Get attendance data for an employee for a specific month"""
    # Get all attendance records for the month
    start_date = datetime(year, month, 1).date()
    end_date = datetime(year, month, calendar.monthrange(year, month)[1]).date()
    
    attendance_records = Attendance.objects.filter(
        civil_servant=civil_servant,
        date__gte=start_date,
        date__lte=end_date
    )
    
    # Count different statuses
    days_present = attendance_records.filter(status='present').count()
    days_absent = attendance_records.filter(status='absent').count()
    days_leave = attendance_records.filter(status='leave').count()
    days_half_day = attendance_records.filter(status='half_day').count()
    
    # Half days count as 0.5
    total_present = days_present + (days_half_day * 0.5) + days_leave
    
    return {
        'days_present': int(total_present),
        'days_absent': days_absent,
        'days_leave': days_leave,
        'days_half_day': days_half_day,
    }


def get_performance_rating(civil_servant, month, year):
    """Get average performance rating for the month"""
    # Get performance records for the last 3 months
    end_date = datetime(year, month, calendar.monthrange(year, month)[1]).date()
    start_date = end_date - timedelta(days=90)
    
    avg_rating = Performance.objects.filter(
        civil_servant=civil_servant,
        evaluation_period_end__gte=start_date,
        evaluation_period_end__lte=end_date
    ).aggregate(Avg('rating'))['rating__avg']
    
    return float(avg_rating) if avg_rating else 0.0


def calculate_performance_bonus(salary_structure, performance_rating, gross_salary):
    """Calculate performance bonus based on rating"""
    if not salary_structure.performance_bonus_enabled:
        return Decimal('0.00')
    
    # Bonus criteria:
    # Rating >= 9.0: Full bonus
    # Rating >= 8.0: 75% bonus
    # Rating >= 7.0: 50% bonus
    # Rating < 7.0: No bonus
    
    bonus_percentage = Decimal('0.00')
    
    if performance_rating >= 9.0:
        bonus_percentage = salary_structure.bonus_percentage
    elif performance_rating >= 8.0:
        bonus_percentage = salary_structure.bonus_percentage * Decimal('0.75')
    elif performance_rating >= 7.0:
        bonus_percentage = salary_structure.bonus_percentage * Decimal('0.50')
    
    bonus_amount = (gross_salary * bonus_percentage) / Decimal('100')
    return bonus_amount.quantize(Decimal('0.01'))


def calculate_attendance_deduction(salary_structure, days_absent, total_working_days):
    """Calculate deduction for absent days"""
    if days_absent <= 0:
        return Decimal('0.00')
    
    # Deduction = per_day_deduction * days_absent
    deduction = salary_structure.per_day_deduction * Decimal(str(days_absent))
    return deduction.quantize(Decimal('0.01'))


def generate_monthly_payroll(civil_servant, month, year, generated_by):
    """
    Generate payroll for an employee for a specific month
    
    Args:
        civil_servant: CivilServant object
        month: Month number (1-12)
        year: Year
        generated_by: User who generated the payroll
    
    Returns:
        Payroll object or None if salary structure not found
    """
    # Check if payroll already exists
    existing_payroll = Payroll.objects.filter(
        civil_servant=civil_servant,
        month=month,
        year=year
    ).first()
    
    if existing_payroll:
        return existing_payroll
    
    # Get salary structure
    salary_structure = get_salary_structure(civil_servant.designation)
    if not salary_structure:
        return None
    
    # Calculate working days
    total_working_days = calculate_working_days(month, year)
    
    # Get attendance data
    attendance_data = get_attendance_data(civil_servant, month, year)
    
    # Get performance rating
    performance_rating = get_performance_rating(civil_servant, month, year)
    
    # Calculate gross salary (before bonus and deductions)
    basic_salary = salary_structure.basic_salary
    hra = salary_structure.hra
    da = salary_structure.da
    ta = salary_structure.ta
    medical_allowance = salary_structure.medical_allowance
    other_allowances = salary_structure.other_allowances
    
    gross_before_bonus = basic_salary + hra + da + ta + medical_allowance + other_allowances
    
    # Calculate performance bonus
    performance_bonus = calculate_performance_bonus(
        salary_structure, 
        performance_rating, 
        gross_before_bonus
    )
    
    # Calculate attendance deduction
    attendance_deduction = calculate_attendance_deduction(
        salary_structure,
        attendance_data['days_absent'],
        total_working_days
    )
    
    # Calculate PF and Tax
    gross_salary = gross_before_bonus + performance_bonus
    pf_deduction = (gross_salary * salary_structure.pf_percentage) / Decimal('100')
    tax_deduction = (gross_salary * salary_structure.tax_percentage) / Decimal('100')
    
    # Create payroll
    payroll = Payroll.objects.create(
        civil_servant=civil_servant,
        month=month,
        year=year,
        basic_salary=basic_salary,
        hra=hra,
        da=da,
        ta=ta,
        medical_allowance=medical_allowance,
        other_allowances=other_allowances,
        performance_bonus=performance_bonus,
        performance_rating=performance_rating,
        total_working_days=total_working_days,
        days_present=attendance_data['days_present'],
        days_absent=attendance_data['days_absent'],
        days_leave=attendance_data['days_leave'],
        attendance_deduction=attendance_deduction,
        pf_deduction=pf_deduction.quantize(Decimal('0.01')),
        tax_deduction=tax_deduction.quantize(Decimal('0.01')),
        other_deductions=Decimal('0.00'),
        gross_salary=gross_salary,
        total_deductions=Decimal('0.00'),
        net_salary=Decimal('0.00'),
        status='draft',
        generated_by=generated_by
    )
    
    # Calculate totals
    payroll.calculate_totals()
    payroll.save()
    
    # Create history entry
    PayrollHistory.objects.create(
        payroll=payroll,
        action='created',
        changed_by=generated_by,
        remarks=f'Payroll generated for {payroll.get_month_name()} {year}'
    )
    
    return payroll


def generate_bulk_payroll(month, year, generated_by, department=None):
    """
    Generate payroll for all active employees
    
    Args:
        month: Month number (1-12)
        year: Year
        generated_by: User who generated the payroll
        department: Optional department filter
    
    Returns:
        Dictionary with success and error counts
    """
    # Get all active employees
    employees = CivilServant.objects.filter(is_active=True)
    
    if department:
        employees = employees.filter(department=department)
    
    results = {
        'success': 0,
        'errors': 0,
        'already_exists': 0,
        'no_salary_structure': 0,
        'details': []
    }
    
    for employee in employees:
        try:
            # Check if already exists
            existing = Payroll.objects.filter(
                civil_servant=employee,
                month=month,
                year=year
            ).exists()
            
            if existing:
                results['already_exists'] += 1
                results['details'].append({
                    'employee': employee.employee_id,
                    'status': 'already_exists'
                })
                continue
            
            # Generate payroll
            payroll = generate_monthly_payroll(employee, month, year, generated_by)
            
            if payroll:
                results['success'] += 1
                results['details'].append({
                    'employee': employee.employee_id,
                    'status': 'success',
                    'net_salary': float(payroll.net_salary)
                })
            else:
                results['no_salary_structure'] += 1
                results['details'].append({
                    'employee': employee.employee_id,
                    'status': 'no_salary_structure'
                })
        
        except Exception as e:
            results['errors'] += 1
            results['details'].append({
                'employee': employee.employee_id,
                'status': 'error',
                'error': str(e)
            })
    
    return results


def process_payroll(payroll, processed_by):
    """Mark payroll as processed"""
    payroll.status = 'processed'
    payroll.processed_at = timezone.now()
    payroll.save()
    
    PayrollHistory.objects.create(
        payroll=payroll,
        action='processed',
        changed_by=processed_by,
        remarks='Payroll processed and ready for payment'
    )
    
    return payroll


def mark_payroll_paid(payroll, paid_by):
    """Mark payroll as paid"""
    payroll.status = 'paid'
    payroll.paid_at = timezone.now()
    payroll.save()
    
    PayrollHistory.objects.create(
        payroll=payroll,
        action='paid',
        changed_by=paid_by,
        remarks='Salary paid to employee'
    )
    
    return payroll


def get_payroll_summary(month, year):
    """Get payroll summary for a month"""
    payrolls = Payroll.objects.filter(month=month, year=year)
    
    summary = {
        'total_employees': payrolls.count(),
        'total_gross': sum(p.gross_salary for p in payrolls),
        'total_deductions': sum(p.total_deductions for p in payrolls),
        'total_net': sum(p.net_salary for p in payrolls),
        'status_breakdown': {
            'draft': payrolls.filter(status='draft').count(),
            'processed': payrolls.filter(status='processed').count(),
            'paid': payrolls.filter(status='paid').count(),
            'cancelled': payrolls.filter(status='cancelled').count(),
        }
    }
    
    return summary
