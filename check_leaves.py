#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'civil_service.settings')
django.setup()

from evaluation.models import LeaveApplication

leaves = LeaveApplication.objects.all().order_by('-id')
print('All leaves (newest first):')
print('-' * 80)
for l in leaves[:10]:
    print(f'ID: {l.id:3d} | Status: {l.status:10s} | Employee: {l.civil_servant.employee_id:15s} | Applied: {l.applied_date.strftime("%Y-%m-%d")}')

print('\n' + '=' * 80)
print(f'Total: {leaves.count()} leaves')
print(f'Pending: {leaves.filter(status="pending").count()}')
print(f'Approved: {leaves.filter(status="approved").count()}')
print(f'Rejected: {leaves.filter(status="rejected").count()}')
