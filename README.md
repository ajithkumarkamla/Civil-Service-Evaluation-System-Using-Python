# Civil Service Evaluation System

A Django-based application for automating civil servant performance evaluation, attendance tracking, complaint management, and promotion eligibility assessment.

## Features
- Admin dashboard with analytics
- Civil servant profile management
- Attendance tracking and reporting
- Performance evaluation with weighted scoring
- Complaint management system
- Promotion eligibility assessment

## Installation

1. Install Python 3.x
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure database in `civil_service/settings.py`

4. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Create superuser:
```bash
python manage.py createsuperuser
```

6. Run server:
```bash
python manage.py runserver
```

## Performance Score Formula
Final Score = w1×Attendance + w2×Performance - w3×Complaints

Default weights: w1=0.3, w2=0.5, w3=0.2
