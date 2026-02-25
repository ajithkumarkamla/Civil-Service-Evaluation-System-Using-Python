"""
Setup script for Civil Service Evaluation System
Run this after installing requirements to set up the database
"""

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'civil_service.settings')
django.setup()

from django.core.management import call_command
from django.contrib.auth.models import User

def setup_database():
    print("Setting up database...")
    
    # Run migrations
    print("\n1. Running migrations...")
    call_command('makemigrations')
    call_command('migrate')
    
    # Create superuser
    print("\n2. Creating superuser...")
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin',
            email='admin@gov.in',
            password='admin123',
            first_name='Admin',
            last_name='User'
        )
        print("Superuser created: username='admin', password='admin123'")
    else:
        print("Superuser already exists")
    
    # Generate sample data
    print("\n3. Generating sample data...")
    call_command('generate_sample_data')
    
    print("\n" + "="*50)
    print("Setup completed successfully!")
    print("="*50)
    print("\nTo start the server, run:")
    print("  python manage.py runserver")
    print("\nAdmin credentials:")
    print("  Username: admin")
    print("  Password: admin123")
    print("\nEmployee credentials (any of these):")
    print("  Username: employee1 to employee10")
    print("  Password: password123")
    print("="*50)

if __name__ == '__main__':
    setup_database()
