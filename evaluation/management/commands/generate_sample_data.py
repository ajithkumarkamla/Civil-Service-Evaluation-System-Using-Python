from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from evaluation.models import Department, CivilServant, EvaluationCriteria, Attendance, Performance, Complaint, Promotion
from datetime import datetime, timedelta
import random

class Command(BaseCommand):
    help = 'Generate sample data for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write('Generating sample data...')

        # Create departments
        departments = []
        dept_names = ['Human Resources', 'Finance', 'IT', 'Administration', 'Public Relations']
        for name in dept_names:
            dept, created = Department.objects.get_or_create(
                code=name[:3].upper(),
                defaults={'name': name, 'description': f'{name} Department'}
            )
            departments.append(dept)
            if created:
                self.stdout.write(f'Created department: {name}')

        # Create evaluation criteria
        criteria, created = EvaluationCriteria.objects.get_or_create(
            name='Standard Evaluation',
            defaults={
                'attendance_weight': 0.3,
                'performance_weight': 0.5,
                'complaint_weight': 0.2,
                'is_active': True
            }
        )
        if created:
            self.stdout.write('Created evaluation criteria')

        # Create civil servants
        for i in range(1, 11):
            username = f'employee{i}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': f'Employee{i}',
                    'last_name': f'Lastname{i}',
                    'email': f'{username}@gov.in',
                    'is_staff': False
                }
            )
            if created:
                user.set_password('password123')
                user.save()

            civil_servant, cs_created = CivilServant.objects.get_or_create(
                user=user,
                defaults={
                    'employee_id': f'EMP{i:04d}',
                    'department': random.choice(departments),
                    'designation': random.choice(['Clerk', 'Officer', 'Manager', 'Senior Officer']),
                    'joining_date': datetime.now().date() - timedelta(days=random.randint(365, 1825)),
                    'phone': f'98765432{i:02d}',
                    'address': f'{i} Government Colony, City',
                    'is_active': True
                }
            )
            
            if cs_created:
                self.stdout.write(f'Created civil servant: {civil_servant.employee_id}')

                # Generate attendance records
                for days_ago in range(60):
                    date = datetime.now().date() - timedelta(days=days_ago)
                    status = random.choices(
                        ['present', 'absent', 'leave', 'half_day'],
                        weights=[70, 10, 15, 5]
                    )[0]
                    Attendance.objects.get_or_create(
                        civil_servant=civil_servant,
                        date=date,
                        defaults={'status': status, 'remarks': ''}
                    )

                # Generate performance records
                for month in range(3):
                    end_date = datetime.now().date() - timedelta(days=month*30)
                    start_date = end_date - timedelta(days=30)
                    Performance.objects.get_or_create(
                        civil_servant=civil_servant,
                        evaluation_period_start=start_date,
                        evaluation_period_end=end_date,
                        defaults={
                            'rating': round(random.uniform(5, 10), 1),
                            'comments': 'Good performance',
                            'evaluated_by': None
                        }
                    )

                # Generate some complaints
                if random.random() < 0.3:
                    for j in range(random.randint(1, 3)):
                        Complaint.objects.get_or_create(
                            complaint_id=f'CMP{i:04d}{j:02d}',
                            defaults={
                                'civil_servant': civil_servant,
                                'complainant_name': f'Citizen {j}',
                                'complainant_contact': f'99887766{j:02d}',
                                'description': 'Sample complaint description',
                                'status': random.choice(['pending', 'investigating', 'resolved', 'dismissed'])
                            }
                        )

        self.stdout.write(self.style.SUCCESS('Sample data generated successfully!'))
