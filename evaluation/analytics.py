import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from django.db.models import Count, Avg
from .models import CivilServant, Attendance, Performance, Complaint, Department
from datetime import datetime, timedelta
import os

def generate_attendance_chart(output_path='media/charts/'):
    """Generate attendance statistics chart"""
    os.makedirs(output_path, exist_ok=True)
    
    # Get attendance data for last 30 days
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    
    attendance_data = Attendance.objects.filter(
        date__range=[start_date, end_date]
    ).values('status').annotate(count=Count('id'))
    
    if not attendance_data:
        return None
    
    df = pd.DataFrame(list(attendance_data))
    
    plt.figure(figsize=(10, 6))
    sns.barplot(data=df, x='status', y='count', palette='viridis')
    plt.title('Attendance Status Distribution (Last 30 Days)')
    plt.xlabel('Status')
    plt.ylabel('Count')
    plt.tight_layout()
    
    filepath = os.path.join(output_path, 'attendance_chart.png')
    plt.savefig(filepath)
    plt.close()
    
    return filepath

def generate_performance_chart(output_path='media/charts/'):
    """Generate performance rating distribution chart"""
    os.makedirs(output_path, exist_ok=True)
    
    performances = Performance.objects.all().values('rating')
    
    if not performances:
        return None
    
    df = pd.DataFrame(list(performances))
    
    plt.figure(figsize=(10, 6))
    plt.hist(df['rating'], bins=10, color='skyblue', edgecolor='black')
    plt.title('Performance Rating Distribution')
    plt.xlabel('Rating')
    plt.ylabel('Frequency')
    plt.tight_layout()
    
    filepath = os.path.join(output_path, 'performance_chart.png')
    plt.savefig(filepath)
    plt.close()
    
    return filepath

def generate_department_chart(output_path='media/charts/'):
    """Generate employee distribution by department"""
    os.makedirs(output_path, exist_ok=True)
    
    dept_data = CivilServant.objects.filter(is_active=True).values(
        'department__name'
    ).annotate(count=Count('id'))
    
    if not dept_data:
        return None
    
    df = pd.DataFrame(list(dept_data))
    df.columns = ['department', 'count']
    
    plt.figure(figsize=(10, 6))
    plt.pie(df['count'], labels=df['department'], autopct='%1.1f%%', startangle=90)
    plt.title('Employee Distribution by Department')
    plt.tight_layout()
    
    filepath = os.path.join(output_path, 'department_chart.png')
    plt.savefig(filepath)
    plt.close()
    
    return filepath

def generate_complaint_trend(output_path='media/charts/'):
    """Generate complaint trend over time"""
    os.makedirs(output_path, exist_ok=True)
    
    # Get complaints for last 6 months
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=180)
    
    complaints = Complaint.objects.filter(
        filed_date__range=[start_date, end_date]
    ).extra(select={'month': "strftime('%%Y-%%m', filed_date)"}).values('month').annotate(count=Count('id')).order_by('month')
    
    if not complaints:
        return None
    
    df = pd.DataFrame(list(complaints))
    
    plt.figure(figsize=(12, 6))
    plt.plot(df['month'], df['count'], marker='o', linewidth=2, markersize=8)
    plt.title('Complaint Trend (Last 6 Months)')
    plt.xlabel('Month')
    plt.ylabel('Number of Complaints')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    filepath = os.path.join(output_path, 'complaint_trend.png')
    plt.savefig(filepath)
    plt.close()
    
    return filepath

def generate_all_charts():
    """Generate all analytics charts"""
    charts = {
        'attendance': generate_attendance_chart(),
        'performance': generate_performance_chart(),
        'department': generate_department_chart(),
        'complaint_trend': generate_complaint_trend()
    }
    return charts

def get_summary_statistics():
    """Get summary statistics for dashboard"""
    total_employees = CivilServant.objects.filter(is_active=True).count()
    total_departments = Department.objects.count()
    
    avg_performance = Performance.objects.aggregate(Avg('rating'))['rating__avg'] or 0
    
    pending_complaints = Complaint.objects.filter(status='pending').count()
    resolved_complaints = Complaint.objects.filter(status='resolved').count()
    
    # Attendance rate for last 30 days
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    
    total_attendance = Attendance.objects.filter(date__range=[start_date, end_date]).count()
    present_attendance = Attendance.objects.filter(
        date__range=[start_date, end_date],
        status='present'
    ).count()
    
    attendance_rate = (present_attendance / total_attendance * 100) if total_attendance > 0 else 0
    
    return {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'avg_performance': round(avg_performance, 2),
        'pending_complaints': pending_complaints,
        'resolved_complaints': resolved_complaints,
        'attendance_rate': round(attendance_rate, 2)
    }
