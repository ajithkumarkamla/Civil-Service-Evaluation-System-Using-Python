#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'civil_service.settings')
django.setup()

from evaluation.models import LeaveApplication, CivilServant
from datetime import date, timedelta

# Get first employee
emp = CivilServant.objects.first()
if emp:
    leave = LeaveApplication.objects.create(
        civil_servant=emp,
        leave_type='casual',
        start_date=date.today() + timedelta(days=1),
        end_date=date.today() + timedelta(days=3),
        reason='Test leave for approval - Please approve this one!',
        status='pending'
    )
    print(f'✅ Created test leave with ID: {leave.id}')
    print(f'   Employee: {emp.employee_id} - {emp.user.get_full_name()}')
    print(f'   Status: {leave.status}')
    print(f'   Dates: {leave.start_date} to {leave.end_date}')
    print(f'\n📝 Now go to: http://127.0.0.1:8000/leaves/{leave.id}/approve/')
    print(f'   Click "Approve" button and check if it works!')
else:
    print('No employees found')
