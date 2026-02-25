#!/usr/bin/env python
"""
Test script to check leave approval functionality
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'civil_service.settings')
django.setup()

from evaluation.models import LeaveApplication
from django.contrib.auth.models import User

# Get a pending leave application
pending_leaves = LeaveApplication.objects.filter(status='pending')
print(f"Found {pending_leaves.count()} pending leave applications")

if pending_leaves.exists():
    leave = pending_leaves.first()
    print(f"\nTesting with Leave ID: {leave.id}")
    print(f"Current status: {leave.status}")
    print(f"Employee: {leave.civil_servant.employee_id}")
    
    # Try to approve it
    leave.status = 'approved'
    leave.save()
    print(f"After save: {leave.status}")
    
    # Refresh from database
    leave.refresh_from_db()
    print(f"After refresh: {leave.status}")
    
    # Check in database
    db_leave = LeaveApplication.objects.get(id=leave.id)
    print(f"From database: {db_leave.status}")
    
    # Reset to pending for testing
    leave.status = 'pending'
    leave.save()
    print(f"\nReset to pending: {leave.status}")
else:
    print("No pending leaves found. Creating a test leave...")
    from evaluation.models import CivilServant
    from datetime import date, timedelta
    
    # Get first employee
    emp = CivilServant.objects.first()
    if emp:
        leave = LeaveApplication.objects.create(
            civil_servant=emp,
            leave_type='casual',
            start_date=date.today(),
            end_date=date.today() + timedelta(days=2),
            reason='Test leave',
            status='pending'
        )
        print(f"Created test leave with ID: {leave.id}")
        print(f"Status: {leave.status}")
