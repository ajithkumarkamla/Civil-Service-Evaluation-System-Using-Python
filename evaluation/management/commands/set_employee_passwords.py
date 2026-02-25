"""
Management command to set employee passwords to their Employee IDs
"""
from django.core.management.base import BaseCommand
from evaluation.models import CivilServant


class Command(BaseCommand):
    help = 'Set all employee passwords to their Employee IDs for easy first-time login'

    def handle(self, *args, **options):
        employees = CivilServant.objects.all()
        count = 0
        
        for employee in employees:
            # Set password to employee_id
            employee.user.set_password(employee.employee_id)
            employee.user.save()
            count += 1
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Set password for {employee.employee_id} ({employee.user.get_full_name()})'
                )
            )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nSuccessfully set passwords for {count} employees.'
            )
        )
        self.stdout.write(
            self.style.WARNING(
                '\nEmployees can now login using their Employee ID as both username and password.'
            )
        )
        self.stdout.write(
            self.style.WARNING(
                'Example: Employee ID "CS001" can login with username="CS001" and password="CS001"'
            )
        )
