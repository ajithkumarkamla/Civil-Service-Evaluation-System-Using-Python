from django.core.management.base import BaseCommand
from evaluation.models import Department

class Command(BaseCommand):
    help = 'Create sample sub-departments for existing departments'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating sub-departments...')

        # Sub-departments structure
        sub_departments_data = {
            'HR': ['Recruitment', 'Payroll', 'Training & Development', 'Employee Relations'],
            'FIN': ['Accounts', 'Audit', 'Budget Planning', 'Treasury'],
            'IT': ['Development', 'Support', 'Infrastructure', 'Security'],
            'ADM': ['General Administration', 'Facilities', 'Records Management'],
            'PUB': ['Media Relations', 'Communications', 'Events Management'],
        }

        created_count = 0
        
        for parent_code, sub_dept_names in sub_departments_data.items():
            try:
                parent_dept = Department.objects.get(code=parent_code)
                
                for sub_name in sub_dept_names:
                    # Generate code from name (first 3 letters + parent code)
                    sub_code = f"{parent_code}-{sub_name[:3].upper()}"
                    
                    sub_dept, created = Department.objects.get_or_create(
                        code=sub_code,
                        defaults={
                            'name': sub_name,
                            'description': f'{sub_name} division of {parent_dept.name}',
                            'parent_department': parent_dept
                        }
                    )
                    
                    if created:
                        created_count += 1
                        self.stdout.write(f'  ✓ Created: {parent_dept.name} → {sub_name}')
                    else:
                        self.stdout.write(f'  - Already exists: {sub_name}')
                        
            except Department.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'  ✗ Parent department {parent_code} not found'))

        self.stdout.write(self.style.SUCCESS(f'\n✓ Created {created_count} sub-departments successfully!'))
        
        # Show summary
        total_depts = Department.objects.count()
        parent_depts = Department.objects.filter(parent_department__isnull=True).count()
        sub_depts = Department.objects.filter(parent_department__isnull=False).count()
        
        self.stdout.write('\nSummary:')
        self.stdout.write(f'  Total Departments: {total_depts}')
        self.stdout.write(f'  Parent Departments: {parent_depts}')
        self.stdout.write(f'  Sub-Departments: {sub_depts}')
