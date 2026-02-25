from datetime import datetime, timedelta
from django.db.models import Count, Avg, Q
from .models import Attendance, Performance, Complaint, EvaluationCriteria
import numpy as np

def calculate_attendance_score(civil_servant, start_date, end_date):
    """Calculate attendance score as percentage of present days"""
    total_days = Attendance.objects.filter(
        civil_servant=civil_servant,
        date__range=[start_date, end_date]
    ).count()
    
    if total_days == 0:
        return 0
    
    present_days = Attendance.objects.filter(
        civil_servant=civil_servant,
        date__range=[start_date, end_date],
        status__in=['present', 'half_day']
    ).count()
    
    # Half days count as 0.5
    half_days = Attendance.objects.filter(
        civil_servant=civil_servant,
        date__range=[start_date, end_date],
        status='half_day'
    ).count()
    
    adjusted_present = present_days - (half_days * 0.5)
    return (adjusted_present / total_days) * 100

def calculate_performance_score(civil_servant, start_date, end_date):
    """Calculate average performance rating"""
    performances = Performance.objects.filter(
        civil_servant=civil_servant,
        evaluation_period_start__gte=start_date,
        evaluation_period_end__lte=end_date
    )
    
    if not performances.exists():
        return 0
    
    avg_rating = performances.aggregate(Avg('rating'))['rating__avg']
    return (avg_rating / 10) * 100  # Normalize to 100

def calculate_complaint_score(civil_servant, start_date, end_date):
    """Calculate normalized complaint score (lower is better)"""
    total_complaints = Complaint.objects.filter(
        civil_servant=civil_servant,
        filed_date__range=[start_date, end_date]
    ).count()
    
    # Normalize: 0 complaints = 0, 10+ complaints = 100
    normalized = min(total_complaints * 10, 100)
    return normalized

def calculate_final_score(civil_servant, start_date=None, end_date=None):
    """
    Calculate final evaluation score using weighted formula:
    Final Score = w1×Attendance + w2×Performance - w3×Complaints
    """
    if not end_date:
        end_date = datetime.now().date()
    if not start_date:
        start_date = end_date - timedelta(days=365)
    
    # Get active evaluation criteria
    criteria = EvaluationCriteria.objects.filter(is_active=True).first()
    if not criteria:
        # Default weights
        w1, w2, w3 = 0.3, 0.5, 0.2
    else:
        w1 = criteria.attendance_weight
        w2 = criteria.performance_weight
        w3 = criteria.complaint_weight
    
    attendance_score = calculate_attendance_score(civil_servant, start_date, end_date)
    performance_score = calculate_performance_score(civil_servant, start_date, end_date)
    complaint_score = calculate_complaint_score(civil_servant, start_date, end_date)
    
    final_score = (w1 * attendance_score) + (w2 * performance_score) - (w3 * complaint_score)
    
    return {
        'final_score': max(0, min(100, final_score)),  # Clamp between 0-100
        'attendance_score': attendance_score,
        'performance_score': performance_score,
        'complaint_score': complaint_score,
        'weights': {'w1': w1, 'w2': w2, 'w3': w3}
    }

def check_promotion_eligibility(civil_servant, min_score=70, min_years=3):
    """Check if civil servant is eligible for promotion"""
    # Check years of service
    years_of_service = (datetime.now().date() - civil_servant.joining_date).days / 365
    if years_of_service < min_years:
        return False, f"Minimum {min_years} years of service required"
    
    # Calculate evaluation score
    score_data = calculate_final_score(civil_servant)
    final_score = score_data['final_score']
    
    if final_score < min_score:
        return False, f"Minimum score of {min_score} required. Current: {final_score:.2f}"
    
    return True, f"Eligible with score: {final_score:.2f}"

def generate_attendance_report(civil_servant, start_date, end_date):
    """Generate detailed attendance report"""
    attendance_records = Attendance.objects.filter(
        civil_servant=civil_servant,
        date__range=[start_date, end_date]
    )
    
    status_counts = attendance_records.values('status').annotate(count=Count('status'))
    
    return {
        'total_days': attendance_records.count(),
        'status_breakdown': {item['status']: item['count'] for item in status_counts},
        'attendance_percentage': calculate_attendance_score(civil_servant, start_date, end_date)
    }
