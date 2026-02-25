"""
Management command to create 10 parent departments with 5 sub-departments each
Total: 60 departments (10 parent + 50 sub-departments)
"""

from django.core.management.base import BaseCommand
from evaluation.models import Department


class Command(BaseCommand):
    help = 'Create 10 parent departments with 5 sub-departments each'

    def handle(self, *args, **kwargs):
        # Department structure: 10 parent departments with 5 sub-departments each
        departments_data = [
            {
                'name': 'Human Resources',
                'code': 'HR',
                'description': 'Manages employee recruitment, training, and welfare',
                'sub_departments': [
                    {'name': 'Recruitment', 'code': 'HR-REC', 'description': 'Employee hiring and onboarding'},
                    {'name': 'Training & Development', 'code': 'HR-TRN', 'description': 'Employee training programs'},
                    {'name': 'Payroll', 'code': 'HR-PAY', 'description': 'Salary and benefits management'},
                    {'name': 'Employee Relations', 'code': 'HR-REL', 'description': 'Employee welfare and relations'},
                    {'name': 'Performance Management', 'code': 'HR-PER', 'description': 'Performance evaluation and appraisal'},
                ]
            },
            {
                'name': 'Finance',
                'code': 'FIN',
                'description': 'Manages financial operations and budgeting',
                'sub_departments': [
                    {'name': 'Accounts', 'code': 'FIN-ACC', 'description': 'Financial accounting and reporting'},
                    {'name': 'Budget Planning', 'code': 'FIN-BUD', 'description': 'Budget preparation and monitoring'},
                    {'name': 'Audit', 'code': 'FIN-AUD', 'description': 'Internal audit and compliance'},
                    {'name': 'Treasury', 'code': 'FIN-TRE', 'description': 'Cash management and investments'},
                    {'name': 'Tax', 'code': 'FIN-TAX', 'description': 'Tax planning and compliance'},
                ]
            },
            {
                'name': 'Information Technology',
                'code': 'IT',
                'description': 'Manages IT infrastructure and digital services',
                'sub_departments': [
                    {'name': 'Software Development', 'code': 'IT-DEV', 'description': 'Application development and maintenance'},
                    {'name': 'Network & Infrastructure', 'code': 'IT-NET', 'description': 'Network and server management'},
                    {'name': 'Cybersecurity', 'code': 'IT-SEC', 'description': 'Information security and data protection'},
                    {'name': 'Help Desk', 'code': 'IT-HLP', 'description': 'Technical support and user assistance'},
                    {'name': 'Database Administration', 'code': 'IT-DBA', 'description': 'Database management and optimization'},
                ]
            },
            {
                'name': 'Administration',
                'code': 'ADM',
                'description': 'General administration and facility management',
                'sub_departments': [
                    {'name': 'Office Management', 'code': 'ADM-OFF', 'description': 'Office operations and coordination'},
                    {'name': 'Facility Management', 'code': 'ADM-FAC', 'description': 'Building and facility maintenance'},
                    {'name': 'Transport', 'code': 'ADM-TRN', 'description': 'Vehicle management and logistics'},
                    {'name': 'Security', 'code': 'ADM-SEC', 'description': 'Security and access control'},
                    {'name': 'Records Management', 'code': 'ADM-REC', 'description': 'Document and records management'},
                ]
            },
            {
                'name': 'Public Relations',
                'code': 'PR',
                'description': 'Manages public communication and media relations',
                'sub_departments': [
                    {'name': 'Media Relations', 'code': 'PR-MED', 'description': 'Press releases and media coordination'},
                    {'name': 'Social Media', 'code': 'PR-SOC', 'description': 'Social media management'},
                    {'name': 'Events Management', 'code': 'PR-EVT', 'description': 'Public events and ceremonies'},
                    {'name': 'Communications', 'code': 'PR-COM', 'description': 'Internal and external communications'},
                    {'name': 'Community Outreach', 'code': 'PR-OUT', 'description': 'Community engagement programs'},
                ]
            },
            {
                'name': 'Legal Affairs',
                'code': 'LEG',
                'description': 'Legal services and compliance',
                'sub_departments': [
                    {'name': 'Legal Advisory', 'code': 'LEG-ADV', 'description': 'Legal consultation and advice'},
                    {'name': 'Contracts', 'code': 'LEG-CON', 'description': 'Contract drafting and review'},
                    {'name': 'Litigation', 'code': 'LEG-LIT', 'description': 'Legal disputes and court cases'},
                    {'name': 'Compliance', 'code': 'LEG-CMP', 'description': 'Regulatory compliance'},
                    {'name': 'Intellectual Property', 'code': 'LEG-IP', 'description': 'IP rights and patents'},
                ]
            },
            {
                'name': 'Planning & Development',
                'code': 'PLD',
                'description': 'Strategic planning and development initiatives',
                'sub_departments': [
                    {'name': 'Strategic Planning', 'code': 'PLD-STR', 'description': 'Long-term strategic planning'},
                    {'name': 'Project Management', 'code': 'PLD-PRJ', 'description': 'Project planning and execution'},
                    {'name': 'Research & Analysis', 'code': 'PLD-RES', 'description': 'Research and data analysis'},
                    {'name': 'Policy Development', 'code': 'PLD-POL', 'description': 'Policy formulation and review'},
                    {'name': 'Monitoring & Evaluation', 'code': 'PLD-MON', 'description': 'Performance monitoring'},
                ]
            },
            {
                'name': 'Procurement',
                'code': 'PRO',
                'description': 'Procurement and supply chain management',
                'sub_departments': [
                    {'name': 'Purchasing', 'code': 'PRO-PUR', 'description': 'Goods and services procurement'},
                    {'name': 'Vendor Management', 'code': 'PRO-VEN', 'description': 'Supplier relations and evaluation'},
                    {'name': 'Inventory', 'code': 'PRO-INV', 'description': 'Stock and inventory management'},
                    {'name': 'Quality Assurance', 'code': 'PRO-QA', 'description': 'Quality control and inspection'},
                    {'name': 'Logistics', 'code': 'PRO-LOG', 'description': 'Supply chain and distribution'},
                ]
            },
            {
                'name': 'Customer Service',
                'code': 'CS',
                'description': 'Citizen services and support',
                'sub_departments': [
                    {'name': 'Front Desk', 'code': 'CS-FRN', 'description': 'Reception and initial assistance'},
                    {'name': 'Call Center', 'code': 'CS-CAL', 'description': 'Phone support and inquiries'},
                    {'name': 'Complaint Resolution', 'code': 'CS-CMP', 'description': 'Grievance handling'},
                    {'name': 'Service Delivery', 'code': 'CS-SRV', 'description': 'Service provision and coordination'},
                    {'name': 'Feedback Management', 'code': 'CS-FBK', 'description': 'Customer feedback and surveys'},
                ]
            },
            {
                'name': 'Training & Capacity Building',
                'code': 'TCB',
                'description': 'Training programs and skill development',
                'sub_departments': [
                    {'name': 'Technical Training', 'code': 'TCB-TEC', 'description': 'Technical skills training'},
                    {'name': 'Leadership Development', 'code': 'TCB-LED', 'description': 'Leadership and management training'},
                    {'name': 'Soft Skills', 'code': 'TCB-SOF', 'description': 'Communication and interpersonal skills'},
                    {'name': 'E-Learning', 'code': 'TCB-ELN', 'description': 'Online training and courses'},
                    {'name': 'Certification Programs', 'code': 'TCB-CER', 'description': 'Professional certifications'},
                ]
            },
        ]

        created_count = 0
        updated_count = 0
        error_count = 0

        self.stdout.write(self.style.WARNING('Creating departments...'))

        for dept_data in departments_data:
            try:
                # Create or get parent department
                parent_dept, created = Department.objects.get_or_create(
                    code=dept_data['code'],
                    defaults={
                        'name': dept_data['name'],
                        'description': dept_data['description'],
                    }
                )

                if created:
                    created_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ Created parent: {parent_dept.name} ({parent_dept.code})')
                    )
                else:
                    updated_count += 1
                    self.stdout.write(
                        self.style.WARNING(f'○ Already exists: {parent_dept.name} ({parent_dept.code})')
                    )

                # Create sub-departments
                for sub_data in dept_data['sub_departments']:
                    try:
                        sub_dept, sub_created = Department.objects.get_or_create(
                            code=sub_data['code'],
                            defaults={
                                'name': sub_data['name'],
                                'description': sub_data['description'],
                                'parent_department': parent_dept,
                            }
                        )

                        if sub_created:
                            created_count += 1
                            self.stdout.write(
                                self.style.SUCCESS(f'  ✓ Created sub: {sub_dept.name} ({sub_dept.code})')
                            )
                        else:
                            updated_count += 1
                            self.stdout.write(
                                self.style.WARNING(f'  ○ Already exists: {sub_dept.name} ({sub_dept.code})')
                            )

                    except Exception as e:
                        error_count += 1
                        self.stdout.write(
                            self.style.ERROR(f'  ✗ Error creating sub-department {sub_data["code"]}: {str(e)}')
                        )

            except Exception as e:
                error_count += 1
                self.stdout.write(
                    self.style.ERROR(f'✗ Error creating parent department {dept_data["code"]}: {str(e)}')
                )

        # Summary
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS(f'✓ Created: {created_count} departments'))
        self.stdout.write(self.style.WARNING(f'○ Already existed: {updated_count} departments'))
        if error_count > 0:
            self.stdout.write(self.style.ERROR(f'✗ Errors: {error_count}'))
        self.stdout.write('='*60)

        # Show total count
        total_depts = Department.objects.count()
        parent_depts = Department.objects.filter(parent_department__isnull=True).count()
        sub_depts = Department.objects.filter(parent_department__isnull=False).count()

        self.stdout.write(f'\nTotal departments in database: {total_depts}')
        self.stdout.write(f'  - Parent departments: {parent_depts}')
        self.stdout.write(f'  - Sub-departments: {sub_depts}')
        self.stdout.write(self.style.SUCCESS('\n✓ Department creation complete!'))
