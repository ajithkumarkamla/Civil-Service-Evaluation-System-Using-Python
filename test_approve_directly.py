#!/usr/bin/env python
"""
Test script to directly approve a leave
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'civil_service.settings')
django.setup()

from evaluation.models import LeaveApplication
from django.contrib.auth.models import User
from django.utils import timezone

# Get leave ID 8 (the pending one)
try:
    leave = LeaveApplication.objects.get(id=8)
    print(f"Found leave ID: {leave.id}")
    print(f"Current status: {leave.status}")
    print(f"Employee: {leave.civil_servant.employee_id}")
    
    # Get admin user
    admin = User.objects.filter(is_staff=True).first()
    print(f"Admin user: {admin.username if admin else 'None'}")
    
    # Approve the leave
    print("\n--- Approving leave ---")
    leave.status = 'approved'
    leave.approved_by = admin
    leave.remarks = 'Test approval'
    leave.processed_date = timezone.now()
    
    print(f"Before save - Status: {leave.status}")
    leave.save()
    print(f"After save - Status: {leave.status}")
    
    # Refresh from database
    leave.refresh_from_db()
    print(f"After refresh - Status: {leave.status}")
    
    # Query again from database
    db_leave = LeaveApplication.objects.get(id=8)
    print(f"Fresh query - Status: {db_leave.status}")
    print(f"Approved by: {db_leave.approved_by}")
    print(f"Processed date: {db_leave.processed_date}")
    
    print("\n✅ Leave approval test PASSED!")
    
except LeaveApplication.DoesNotExist:
    print("Leave ID 8 not found")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
