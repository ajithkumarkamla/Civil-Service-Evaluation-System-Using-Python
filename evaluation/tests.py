from django.test import TestCase
from django.contrib.auth.models import User
from datetime import datetime, timedelta
from .models import Department, CivilServant, Attendance, Performance, Complaint, EvaluationCriteria
from .utils import calculate_final_score, check_promotion_eligibility, calculate_attendance_score

class CivilServantModelTest(TestCase):
    def setUp(self):
        self.department = Department.objects.create(
            name='IT Department',
            code='IT',
            description='Information Technology'
        )
        
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            first_name='Test',
            last_name='User',
            email='test@gov.in'
        )
        
        self.civil_servant = CivilServant.objects.create(
            user=self.user,
            employee_id='EMP0001',
            department=self.department,
            designation='Officer',
            joining_date=datetime.now().date() - timedelta(days=1095),  # 3 years ago
            phone='9876543210',
            address='Test Address',
            is_active=True
        )

    def test_civil_servant_creation(self):
        self.assertEqual(self.civil_servant.employee_id, 'EMP0001')
        self.assertEqual(self.civil_servant.user.username, 'testuser')
        self.assertTrue(self.civil_servant.is_active)

class AttendanceTest(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name='HR', code='HR')
        self.user = User.objects.create_user(username='emp1', password='pass')
        self.civil_servant = CivilServant.objects.create(
            user=self.user,
            employee_id='EMP0002',
            department=self.department,
            designation='Clerk',
            joining_date=datetime.now().date() - timedelta(days=365),
            phone='1234567890',
            address='Address'
        )

    def test_attendance_score_calculation(self):
        # Create attendance records
        for i in range(10):
            Attendance.objects.create(
                civil_servant=self.civil_servant,
                date=datetime.now().date() - timedelta(days=i),
                status='present'
            )
        
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=10)
        score = calculate_attendance_score(self.civil_servant, start_date, end_date)
        
        self.assertEqual(score, 100.0)

class PerformanceTest(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name='Finance', code='FIN')
        self.user = User.objects.create_user(username='emp2', password='pass')
        self.civil_servant = CivilServant.objects.create(
            user=self.user,
            employee_id='EMP0003',
            department=self.department,
            designation='Manager',
            joining_date=datetime.now().date() - timedelta(days=1460),  # 4 years
            phone='9999999999',
            address='Address'
        )

    def test_performance_evaluation(self):
        Performance.objects.create(
            civil_servant=self.civil_servant,
            evaluation_period_start=datetime.now().date() - timedelta(days=30),
            evaluation_period_end=datetime.now().date(),
            rating=8.5,
            comments='Excellent work',
            evaluated_by=None
        )
        
        performance = Performance.objects.filter(civil_servant=self.civil_servant).first()
        self.assertEqual(performance.rating, 8.5)

class EvaluationScoreTest(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name='Admin', code='ADM')
        self.user = User.objects.create_user(username='emp3', password='pass')
        self.civil_servant = CivilServant.objects.create(
            user=self.user,
            employee_id='EMP0004',
            department=self.department,
            designation='Officer',
            joining_date=datetime.now().date() - timedelta(days=1095),
            phone='8888888888',
            address='Address'
        )
        
        # Create evaluation criteria
        EvaluationCriteria.objects.create(
            name='Test Criteria',
            attendance_weight=0.3,
            performance_weight=0.5,
            complaint_weight=0.2,
            is_active=True
        )

    def test_final_score_calculation(self):
        # Add attendance
        for i in range(30):
            Attendance.objects.create(
                civil_servant=self.civil_servant,
                date=datetime.now().date() - timedelta(days=i),
                status='present'
            )
        
        # Add performance
        Performance.objects.create(
            civil_servant=self.civil_servant,
            evaluation_period_start=datetime.now().date() - timedelta(days=30),
            evaluation_period_end=datetime.now().date(),
            rating=9.0,
            comments='Great',
            evaluated_by=None
        )
        
        score_data = calculate_final_score(self.civil_servant)
        
        self.assertGreater(score_data['final_score'], 0)
        self.assertLessEqual(score_data['final_score'], 100)

class PromotionEligibilityTest(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name='PR', code='PR')
        self.user = User.objects.create_user(username='emp4', password='pass')
        self.civil_servant = CivilServant.objects.create(
            user=self.user,
            employee_id='EMP0005',
            department=self.department,
            designation='Senior Officer',
            joining_date=datetime.now().date() - timedelta(days=1460),  # 4 years
            phone='7777777777',
            address='Address'
        )
        
        EvaluationCriteria.objects.create(
            name='Standard',
            attendance_weight=0.3,
            performance_weight=0.5,
            complaint_weight=0.2,
            is_active=True
        )

    def test_promotion_eligibility_years(self):
        # Test with insufficient years
        young_user = User.objects.create_user(username='young', password='pass')
        young_servant = CivilServant.objects.create(
            user=young_user,
            employee_id='EMP0006',
            department=self.department,
            designation='Clerk',
            joining_date=datetime.now().date() - timedelta(days=365),  # 1 year
            phone='6666666666',
            address='Address'
        )
        
        is_eligible, msg = check_promotion_eligibility(young_servant)
        self.assertFalse(is_eligible)
        self.assertIn('years', msg.lower())
