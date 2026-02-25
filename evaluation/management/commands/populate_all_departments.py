"""
Management command to add minimum 10 employees to each department
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from evaluation.models import CivilServant, Department, Attendance, Performance, SalaryStructure
from evaluation.payroll_utils import generate_monthly_payroll
from datetime import datetime, timedelta, date
from decimal import Decimal
import random


class Command(BaseCommand):
    help = 'Add minimum 10 employees to each department with attendance, performance, and payroll'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('Populating all departments with employees...'))

        # Create salary structures if needed
        self.create_salary_structures()

        # Get all departments
        departments = Department.objects.all()
        if not departments:
            self.stdout.write(self.style.ERROR('No departments found!'))
            return

        self.stdout.write(f'Found {departments.count()} departments')

        # Indian names pool
        first_names = [
            'Rajesh', 'Priya', 'Kumar', 'Lakshmi', 'Vijay', 'Divya', 'Arun', 'Meena',
            'Karthik', 'Sangeetha', 'Ravi', 'Deepa', 'Suresh', 'Kavitha', 'Ganesh',
            'Nithya', 'Prakash', 'Sowmya', 'Ramesh', 'Anitha', 'Senthil', 'Malini',
            'Murali', 'Revathi', 'Bala', 'Shanthi', 'Venkat', 'Geetha', 'Mohan', 'Radha',
            'Siva', 'Vasantha', 'Arjun', 'Mythili', 'Dinesh', 'Sumathi', 'Gopal', 'Lalitha',
            'Ashok', 'Kamala', 'Naresh', 'Parvathi', 'Sanjay', 'Uma', 'Vinod', 'Saraswathi',
            'Mahesh', 'Indira', 'Naveen', 'Jayanthi', 'Praveen', 'Durga', 'Sathish', 'Valli',
            'Ramesh', 'Chitra', 'Sunil', 'Padma', 'Ajay', 'Rekha', 'Manoj', 'Shobha'
        ]
        
        last_names = [
            'Kumar', 'Raj', 'Prasad', 'Iyer', 'Reddy', 'Sharma', 'Nair', 'Menon',
            'Pillai', 'Krishnan', 'Murugan', 'Selvam', 'Rajan', 'Balan', 'Mohan',
            'Sundaram', 'Venkat', 'Subramanian', 'Natarajan', 'Srinivasan', 'Ramachandran',
            'Gopalan', 'Narayanan', 'Swaminathan', 'Raghavan', 'Balakrishnan', 'Chandran',
            'Raman', 'Shankar', 'Anand', 'Varma', 'Rao', 'Murthy', 'Sastry', 'Acharya'
        ]

        designations = ['Senior Officer', 'Officer', 'Clerk']

        total_created = 0
        total_payrolls = 0
        employee_counter = 21  # Start from 21 (already have 20)

        # Get admin user
        admin_user = User.objects.filter(is_staff=True).first()
        if not admin_user:
            self.stdout.write(self.style.ERROR('No admin user found!'))
            return

        # Process each department
        for dept in departments:
            current_count = dept.civilservant_set.count()
            needed = max(0, 10 - current_count)

            if needed == 0:
                self.stdout.write(
                    self.style.SUCCESS(f'✓ {dept.name} ({dept.code}) - Already has {current_count} employees')
                )
                continue

            self.stdout.write(f'\n{dept.name} ({dept.code}) - Adding {needed} employees...')

            for i in range(needed):
                try:
                    employee_id = f'EMP{str(employee_counter).zfill(3)}'
                    username = f'emp{employee_counter}'

                    # Check if exists
                    if User.objects.filter(username=username).exists():
                        employee_counter += 1
                        continue

                    # Random name
                    first_name = random.choice(first_names)
                    last_name = random.choice(last_names)

                    # Create user
                    user = User.objects.create_user(
                        username=username,
                        email=f'{username}@civilservice.gov.in',
                        first_name=first_name,
                        last_name=last_name,
                        password=employee_id
                    )

                    # Create civil servant
                    designation = random.choice(designations)
                    joining_date = date.today() - timedelta(days=random.randint(365, 1825))

                    civil_servant = CivilServant.objects.create(
                        user=user,
                        employee_id=employee_id,
                        designation=designation,
                        department=dept,
                        joining_date=joining_date,
                        is_active=True
                    )

                    # Create attendance
                    self.create_attendance_for_employee(civil_servant)

                    # Create performance
                    self.create_performance_for_employee(civil_servant, admin_user)

                    # Generate payroll
                    try:
                        payroll = generate_monthly_payroll(
                            civil_servant,
                            datetime.now().month,
                            datetime.now().year,
                            admin_user
                        )
                        if payroll:
                            total_payrolls += 1
                    except:
                        pass

                    total_created += 1
                    employee_counter += 1

                    self.stdout.write(
                        self.style.SUCCESS(f'  ✓ {employee_id} - {user.get_full_name()} ({designation})')
                    )

                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'  ✗ Error: {str(e)}'))
                    employee_counter += 1

        # Summary
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS(f'✓ Created {total_created} new employees'))
        self.stdout.write(self.style.SUCCESS(f'✓ Generated {total_payrolls} payrolls'))
        self.stdout.write('='*60)

        # Final stats
        total_employees = CivilServant.objects.count()
        total_depts = Department.objects.count()
        
        self.stdout.write(f'\nFinal Statistics:')
        self.stdout.write(f'  Total Departments: {total_depts}')
        self.stdout.write(f'  Total Employees: {total_employees}')
        self.stdout.write(f'  Average per Department: {total_employees/total_depts:.1f}')
        
        # Show departments with employee count
        self.stdout.write(f'\nDepartments with < 10 employees:')
        for dept in Department.objects.all():
            count = dept.civilservant_set.count()
            if count < 10:
                self.stdout.write(f'  {dept.name}: {count} employees')

        self.stdout.write(self.style.SUCCESS('\n✓ All departments populated!'))

    def create_salary_structures(self):
        """Create salary structures"""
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

    def create_attendance_for_employee(self, employee):
        """Create attendance for current month"""
        today = date.today()
        start_date = date(today.year, today.month, 1)
        current_date = start_date

        while current_date <= today:
            if current_date.weekday() != 6:  # Skip Sundays
                rand = random.random()
                if rand < 0.90:
                    status = 'present'
                elif rand < 0.95:
                    status = 'absent'
                else:
                    status = 'leave'

                Attendance.objects.get_or_create(
                    civil_servant=employee,
                    date=current_date,
                    defaults={'status': status}
                )

            current_date += timedelta(days=1)

    def create_performance_for_employee(self, employee, admin_user):
        """Create performance records"""
        today = date.today()
        
        for months_ago in [1, 2]:
            if random.random() < 0.8:  # 80% chance
                eval_date = today - timedelta(days=30 * months_ago)
                rating = random.uniform(7.0, 10.0)

                Performance.objects.get_or_create(
                    civil_servant=employee,
                    evaluation_period_start=eval_date - timedelta(days=30),
                    evaluation_period_end=eval_date,
                    defaults={
                        'rating': round(rating, 1),
                        'comments': f'Performance evaluation',
                        'evaluated_by': admin_user
                    }
                )
