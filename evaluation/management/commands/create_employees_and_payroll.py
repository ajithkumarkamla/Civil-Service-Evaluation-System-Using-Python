"""
Management command to create 20 employees with complete data and generate payroll
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from evaluation.models import CivilServant, Department, Attendance, Performance, SalaryStructure
from evaluation.payroll_utils import generate_monthly_payroll
from datetime import datetime, timedelta, date
from decimal import Decimal
import random


class Command(BaseCommand):
    help = 'Create 20 employees with attendance, performance, and payroll'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('Creating 20 employees with complete data...'))

        # First, create salary structures if they don't exist
        self.create_salary_structures()

        # Get departments
        departments = list(Department.objects.all())
        if not departments:
            self.stdout.write(self.style.ERROR('No departments found! Please create departments first.'))
            return

        # Employee data
        designations = ['Senior Officer', 'Officer', 'Clerk']
        first_names = ['Rajesh', 'Priya', 'Kumar', 'Lakshmi', 'Vijay', 'Divya', 'Arun', 'Meena', 
                      'Karthik', 'Sangeetha', 'Ravi', 'Deepa', 'Suresh', 'Kavitha', 'Ganesh',
                      'Nithya', 'Prakash', 'Sowmya', 'Ramesh', 'Anitha']
        last_names = ['Kumar', 'Raj', 'Prasad', 'Iyer', 'Reddy', 'Sharma', 'Nair', 'Menon',
                     'Pillai', 'Krishnan', 'Murugan', 'Selvam', 'Rajan', 'Balan', 'Mohan',
                     'Sundaram', 'Venkat', 'Subramanian', 'Natarajan', 'Srinivasan']

        created_employees = []
        created_count = 0
        error_count = 0

        for i in range(20):
            try:
                employee_id = f'EMP{str(i+1).zfill(3)}'
                username = f'emp{i+1}'
                
                # Check if user already exists
                if User.objects.filter(username=username).exists():
                    self.stdout.write(self.style.WARNING(f'  ○ User {username} already exists, skipping...'))
                    continue

                # Create user
                user = User.objects.create_user(
                    username=username,
                    email=f'{username}@civilservice.gov.in',
                    first_name=first_names[i],
                    last_name=last_names[i],
                    password=employee_id  # Password is same as employee_id
                )

                # Create civil servant
                designation = random.choice(designations)
                department = random.choice(departments)
                joining_date = date.today() - timedelta(days=random.randint(365, 1825))  # 1-5 years ago

                civil_servant = CivilServant.objects.create(
                    user=user,
                    employee_id=employee_id,
                    designation=designation,
                    department=department,
                    joining_date=joining_date,
                    is_active=True
                )

                created_employees.append(civil_servant)
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'  ✓ Created: {employee_id} - {user.get_full_name()} ({designation})')
                )

            except Exception as e:
                error_count += 1
                self.stdout.write(self.style.ERROR(f'  ✗ Error creating employee {i+1}: {str(e)}'))

        self.stdout.write(f'\n✓ Created {created_count} employees')

        # Create attendance records for current month
        self.stdout.write(self.style.WARNING('\nCreating attendance records...'))
        self.create_attendance_records(created_employees)

        # Create performance records
        self.stdout.write(self.style.WARNING('\nCreating performance records...'))
        self.create_performance_records(created_employees)

        # Generate payroll for current month
        self.stdout.write(self.style.WARNING('\nGenerating payroll...'))
        self.generate_payroll_records(created_employees)

        # Summary
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS(f'✓ Total employees created: {created_count}'))
        if error_count > 0:
            self.stdout.write(self.style.ERROR(f'✗ Errors: {error_count}'))
        self.stdout.write('='*60)
        self.stdout.write(self.style.SUCCESS('\n✓ All data created successfully!'))

    def create_salary_structures(self):
        """Create salary structures if they don't exist"""
        structures = [
            {
                'designation': 'Senior Officer',
                'basic_salary': Decimal('50000.00'),
                'hra': Decimal('15000.00'),
                'da': Decimal('10000.00'),
                'ta': Decimal('5000.00'),
                'medical_allowance': Decimal('2000.00'),
                'other_allowances': Decimal('3000.00'),
                'pf_percentage': Decimal('12.00'),
                'tax_percentage': Decimal('5.00'),
                'performance_bonus_enabled': True,
                'bonus_percentage': Decimal('10.00'),
                'per_day_deduction': Decimal('2000.00')
            },
            {
                'designation': 'Officer',
                'basic_salary': Decimal('40000.00'),
                'hra': Decimal('12000.00'),
                'da': Decimal('8000.00'),
                'ta': Decimal('4000.00'),
                'medical_allowance': Decimal('1500.00'),
                'other_allowances': Decimal('2500.00'),
                'pf_percentage': Decimal('12.00'),
                'tax_percentage': Decimal('5.00'),
                'performance_bonus_enabled': True,
                'bonus_percentage': Decimal('10.00'),
                'per_day_deduction': Decimal('1500.00')
            },
            {
                'designation': 'Clerk',
                'basic_salary': Decimal('30000.00'),
                'hra': Decimal('9000.00'),
                'da': Decimal('6000.00'),
                'ta': Decimal('3000.00'),
                'medical_allowance': Decimal('1000.00'),
                'other_allowances': Decimal('2000.00'),
                'pf_percentage': Decimal('12.00'),
                'tax_percentage': Decimal('5.00'),
                'performance_bonus_enabled': True,
                'bonus_percentage': Decimal('10.00'),
                'per_day_deduction': Decimal('1000.00')
            }
        ]

        for struct_data in structures:
            SalaryStructure.objects.get_or_create(
                designation=struct_data['designation'],
                defaults=struct_data
            )

        self.stdout.write(self.style.SUCCESS('✓ Salary structures ready'))

    def create_attendance_records(self, employees):
        """Create attendance records for current month"""
        today = date.today()
        start_date = date(today.year, today.month, 1)
        
        # Get all days in current month up to today
        current_date = start_date
        attendance_count = 0

        while current_date <= today:
            # Skip Sundays
            if current_date.weekday() != 6:
                for emp in employees:
                    # 90% present, 5% absent, 5% leave
                    rand = random.random()
                    if rand < 0.90:
                        status = 'present'
                    elif rand < 0.95:
                        status = 'absent'
                    else:
                        status = 'leave'

                    Attendance.objects.get_or_create(
                        civil_servant=emp,
                        date=current_date,
                        defaults={'status': status}
                    )
                    attendance_count += 1

            current_date += timedelta(days=1)

        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {attendance_count} attendance records'))

    def create_performance_records(self, employees):
        """Create performance records"""
        today = date.today()
        performance_count = 0

        for emp in employees:
            # Create 2-3 performance records for last 3 months
            for months_ago in [1, 2, 3]:
                if random.random() < 0.7:  # 70% chance
                    eval_date = today - timedelta(days=30 * months_ago)
                    rating = random.uniform(7.0, 10.0)

                    Performance.objects.get_or_create(
                        civil_servant=emp,
                        evaluation_period_start=eval_date - timedelta(days=30),
                        evaluation_period_end=eval_date,
                        defaults={
                            'rating': round(rating, 1),
                            'comments': f'Performance evaluation for {emp.employee_id}',
                            'evaluated_by': User.objects.filter(is_staff=True).first()
                        }
                    )
                    performance_count += 1

        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {performance_count} performance records'))

    def generate_payroll_records(self, employees):
        """Generate payroll for current month"""
        today = date.today()
        month = today.month
        year = today.year
        
        # Get admin user for generated_by
        admin_user = User.objects.filter(is_staff=True).first()
        if not admin_user:
            self.stdout.write(self.style.ERROR('  ✗ No admin user found!'))
            return

        payroll_count = 0
        for emp in employees:
            try:
                payroll = generate_monthly_payroll(emp, month, year, admin_user)
                if payroll:
                    payroll_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'  ✓ Payroll: {emp.employee_id} - Net: ₹{payroll.net_salary}'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(f'  ○ No salary structure for {emp.designation}')
                    )
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  ✗ Error generating payroll for {emp.employee_id}: {str(e)}'))

        self.stdout.write(self.style.SUCCESS(f'  ✓ Generated {payroll_count} payrolls'))
