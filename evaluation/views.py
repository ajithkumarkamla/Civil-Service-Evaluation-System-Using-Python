from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Count, Avg, Q
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.csrf import ensure_csrf_cookie
from datetime import datetime, timedelta
from .models import CivilServant, Attendance, Performance, Complaint, Promotion, Department, LeaveApplication
from .utils import calculate_final_score, check_promotion_eligibility, generate_attendance_report
from .exports import export_attendance_excel, export_performance_excel, export_employee_report_pdf
from .analytics import generate_all_charts, get_summary_statistics

def is_admin(user):
    """Check if user is admin"""
    return user.is_staff or user.is_superuser

def get_civil_servant_or_403(user):
    """Get civil servant profile or return None"""
    try:
        return user.civilservant
    except CivilServant.DoesNotExist:
        return None

def can_view_employee_data(user, employee_id):
    """Check if user can view employee data"""
    if is_admin(user):
        return True
    civil_servant = get_civil_servant_or_403(user)
    return civil_servant and civil_servant.employee_id == employee_id

@ensure_csrf_cookie
def login_view(request):
    """Custom login view - Supports Employee ID as username/password"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Try normal authentication first
        user = authenticate(request, username=username, password=password)
        
        # If normal auth fails, try Employee ID login
        if user is None:
            try:
                # Check if username is an Employee ID
                civil_servant = CivilServant.objects.get(employee_id=username.upper())
                
                # Try to authenticate with employee_id as both username and password
                user = authenticate(request, username=civil_servant.user.username, password=username)
                
                # If that fails, check if password matches employee_id
                if user is None and password.upper() == username.upper():
                    # Auto-login with employee_id
                    user = civil_servant.user
                    # Set the password to employee_id if not already set
                    if not user.check_password(username):
                        user.set_password(username)
                        user.save()
                    # Authenticate again
                    user = authenticate(request, username=user.username, password=username)
            except CivilServant.DoesNotExist:
                pass
        
        if user is not None:
            login(request, user)
            
            # Get employee name if available
            try:
                civil_servant = user.civilservant
                employee_name = user.get_full_name() or civil_servant.employee_id
                messages.success(request, f'Welcome back, {employee_name}!')
            except:
                messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            
            # Redirect to next page or dashboard
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid Employee ID or password.')
    
    return render(request, 'evaluation/login.html')

@login_required
def dashboard(request):
    """Main dashboard view"""
    if request.user.is_staff:
        return admin_dashboard(request)
    else:
        return civil_servant_dashboard(request)

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Enhanced admin dashboard with comprehensive analytics"""
    from django.db.models import Count, Avg, Q
    from datetime import date, timedelta
    
    # Basic counts
    total_employees = CivilServant.objects.filter(is_active=True).count()
    total_departments = Department.objects.count()
    pending_complaints = Complaint.objects.filter(status='pending').count()
    pending_leaves = LeaveApplication.objects.filter(status='pending').count()
    
    # Today's attendance
    today = date.today()
    today_present = Attendance.objects.filter(date=today, status='present').count()
    today_absent = Attendance.objects.filter(date=today, status='absent').count()
    today_attendance_percentage = round((today_present / total_employees * 100), 1) if total_employees > 0 else 0
    
    # This month's statistics
    this_month = datetime.now().month
    this_year = datetime.now().year
    
    # Monthly performance average
    monthly_performance = Performance.objects.filter(
        created_at__month=this_month,
        created_at__year=this_year
    ).aggregate(Avg('rating'))['rating__avg']
    monthly_performance = round(monthly_performance, 1) if monthly_performance else 0
    
    # Active promotions (eligible but not yet promoted)
    active_promotions = Promotion.objects.filter(
        is_eligible=True,
        promotion_date__isnull=True
    ).count()
    
    # New joiners this month
    new_joiners = CivilServant.objects.filter(
        joining_date__month=this_month,
        joining_date__year=this_year
    ).count()
    
    # Top performers this month
    top_performers = Performance.objects.filter(
        created_at__month=this_month,
        created_at__year=this_year
    ).select_related('civil_servant').order_by('-rating')[:5]
    
    # Employees on leave today
    on_leave_today = LeaveApplication.objects.filter(
        start_date__lte=today,
        end_date__gte=today,
        status='approved'
    ).select_related('civil_servant')[:10]
    
    # Upcoming birthdays (next 7 days)
    today_day = today.day
    today_month = today.month
    next_week = today + timedelta(days=7)
    
    upcoming_birthdays = CivilServant.objects.filter(
        is_active=True
    ).select_related('user')[:10]  # Simplified for now
    
    # Recent activities (last 10)
    recent_activities = []
    
    # Add recent leave applications
    recent_leaves = LeaveApplication.objects.select_related('civil_servant').order_by('-applied_date')[:3]
    for leave in recent_leaves:
        recent_activities.append({
            'icon': 'bi-calendar-x',
            'user': leave.civil_servant.user.get_full_name(),
            'action': f'applied for leave from {leave.start_date} to {leave.end_date}',
            'time': leave.applied_date,
            'color': 'info'
        })
    
    # Add recent performance evaluations
    recent_perfs = Performance.objects.select_related('civil_servant').order_by('-created_at')[:3]
    for perf in recent_perfs:
        recent_activities.append({
            'icon': 'bi-star-fill',
            'user': perf.civil_servant.user.get_full_name(),
            'action': f'received performance rating of {perf.rating}/10',
            'time': perf.created_at,
            'color': 'success'
        })
    
    # Add recent complaints
    recent_comps = Complaint.objects.select_related('civil_servant').order_by('-filed_date')[:2]
    for comp in recent_comps:
        recent_activities.append({
            'icon': 'bi-exclamation-triangle',
            'user': comp.civil_servant.user.get_full_name(),
            'action': f'filed a complaint: {comp.complaint_id}',
            'time': comp.filed_date,
            'color': 'warning'
        })
    
    # Sort activities by time
    recent_activities.sort(key=lambda x: x['time'], reverse=True)
    recent_activities = recent_activities[:10]
    
    # Department-wise statistics
    dept_stats = Department.objects.annotate(
        emp_count=Count('civilservant'),
        avg_performance=Avg('civilservant__performance__rating')
    ).order_by('-emp_count')[:5]
    
    # Leave statistics
    leave_stats = {
        'approved': LeaveApplication.objects.filter(status='approved').count(),
        'pending': LeaveApplication.objects.filter(status='pending').count(),
        'rejected': LeaveApplication.objects.filter(status='rejected').count(),
    }
    
    # Complaint statistics
    complaint_stats = {
        'pending': Complaint.objects.filter(status='pending').count(),
        'resolved': Complaint.objects.filter(status='resolved').count(),
        'investigating': Complaint.objects.filter(status='investigating').count(),
    }
    
    # Recent performance data
    recent_performances = Performance.objects.select_related('civil_servant').order_by('-created_at')[:10]
    
    # Get summary statistics
    stats = get_summary_statistics()
    
    # Generate charts
    charts = generate_all_charts()
    
    context = {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'pending_complaints': pending_complaints,
        'pending_leaves': pending_leaves,
        'today_present': today_present,
        'today_absent': today_absent,
        'today_attendance_percentage': today_attendance_percentage,
        'monthly_performance': monthly_performance,
        'active_promotions': active_promotions,
        'new_joiners': new_joiners,
        'top_performers': top_performers,
        'on_leave_today': on_leave_today,
        'upcoming_birthdays': upcoming_birthdays,
        'recent_activities': recent_activities,
        'dept_stats': dept_stats,
        'leave_stats': leave_stats,
        'complaint_stats': complaint_stats,
        'recent_performances': recent_performances,
        'stats': stats,
        'charts': charts,
    }
    return render(request, 'evaluation/admin_dashboard.html', context)

@login_required
def civil_servant_dashboard(request):
    """Enhanced civil servant personal dashboard"""
    from django.db.models import Count, Avg
    from datetime import date
    
    try:
        civil_servant = request.user.civilservant
    except CivilServant.DoesNotExist:
        messages.error(request, "No civil servant profile found.")
        return redirect('home')
    
    # Get recent attendance
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    attendance_report = generate_attendance_report(civil_servant, start_date, end_date)
    
    # Get recent performance
    recent_performance = Performance.objects.filter(civil_servant=civil_servant).order_by('-created_at').first()
    
    # Calculate evaluation score
    score_data = calculate_final_score(civil_servant)
    
    # Check promotion eligibility
    is_eligible, eligibility_msg = check_promotion_eligibility(civil_servant)
    
    # Get leave applications
    leave_applications = LeaveApplication.objects.filter(civil_servant=civil_servant).order_by('-applied_date')[:5]
    
    # Additional statistics
    today = date.today()
    this_month = datetime.now().month
    this_year = datetime.now().year
    
    # Total counts
    total_attendance = Attendance.objects.filter(civil_servant=civil_servant).count()
    total_performance = Performance.objects.filter(civil_servant=civil_servant).count()
    total_complaints = Complaint.objects.filter(civil_servant=civil_servant).count()
    total_leaves = LeaveApplication.objects.filter(civil_servant=civil_servant).count()
    
    # This month's attendance
    month_attendance = Attendance.objects.filter(
        civil_servant=civil_servant,
        date__month=this_month,
        date__year=this_year
    )
    month_present = month_attendance.filter(status='present').count()
    month_total = month_attendance.count()
    month_attendance_percentage = round((month_present / month_total * 100), 1) if month_total > 0 else 0
    
    # Average performance rating
    avg_performance = Performance.objects.filter(
        civil_servant=civil_servant
    ).aggregate(Avg('rating'))['rating__avg']
    avg_performance = round(avg_performance, 1) if avg_performance else 0
    
    # Pending leaves
    pending_leaves = LeaveApplication.objects.filter(
        civil_servant=civil_servant,
        status='pending'
    ).count()
    
    # Recent activities (last 5)
    recent_activities = []
    
    # Recent attendance
    recent_att = Attendance.objects.filter(civil_servant=civil_servant).order_by('-date')[:3]
    for att in recent_att:
        # Convert date to naive datetime for consistent sorting
        from django.utils import timezone
        att_datetime = datetime.combine(att.date, datetime.min.time())
        # Make timezone-naive if needed
        if timezone.is_aware(att_datetime):
            att_datetime = timezone.make_naive(att_datetime)
        recent_activities.append({
            'icon': 'bi-calendar-check' if att.status == 'present' else 'bi-calendar-x',
            'action': f'Marked {att.get_status_display()} on {att.date}',
            'time': att_datetime,
            'color': 'success' if att.status == 'present' else 'danger'
        })
    
    # Recent performance
    recent_perfs = Performance.objects.filter(civil_servant=civil_servant).order_by('-created_at')[:2]
    for perf in recent_perfs:
        from django.utils import timezone
        # Make timezone-naive for consistent comparison
        perf_time = perf.created_at
        if timezone.is_aware(perf_time):
            perf_time = timezone.make_naive(perf_time)
        recent_activities.append({
            'icon': 'bi-star-fill',
            'action': f'Performance rating: {perf.rating}/10',
            'time': perf_time,
            'color': 'info'
        })
    
    # Sort by time (now all naive datetime objects)
    recent_activities.sort(key=lambda x: x['time'], reverse=True)
    recent_activities = recent_activities[:5]
    
    # Performance history (last 6 evaluations)
    performance_history = Performance.objects.filter(
        civil_servant=civil_servant
    ).order_by('-created_at')[:6]
    
    # Attendance breakdown (last 30 days)
    attendance_breakdown = Attendance.objects.filter(
        civil_servant=civil_servant,
        date__gte=start_date,
        date__lte=end_date
    ).values('status').annotate(count=Count('status'))
    
    # Leave statistics
    leave_stats = {
        'approved': LeaveApplication.objects.filter(civil_servant=civil_servant, status='approved').count(),
        'pending': LeaveApplication.objects.filter(civil_servant=civil_servant, status='pending').count(),
        'rejected': LeaveApplication.objects.filter(civil_servant=civil_servant, status='rejected').count(),
    }
    
    # Complaint statistics
    complaint_stats = {
        'pending': Complaint.objects.filter(civil_servant=civil_servant, status='pending').count(),
        'resolved': Complaint.objects.filter(civil_servant=civil_servant, status='resolved').count(),
        'investigating': Complaint.objects.filter(civil_servant=civil_servant, status='investigating').count(),
    }
    
    context = {
        'civil_servant': civil_servant,
        'attendance_report': attendance_report,
        'recent_performance': recent_performance,
        'score_data': score_data,
        'is_eligible': is_eligible,
        'eligibility_msg': eligibility_msg,
        'leave_applications': leave_applications,
        'total_attendance': total_attendance,
        'total_performance': total_performance,
        'total_complaints': total_complaints,
        'total_leaves': total_leaves,
        'month_attendance_percentage': month_attendance_percentage,
        'avg_performance': avg_performance,
        'pending_leaves': pending_leaves,
        'recent_activities': recent_activities,
        'performance_history': performance_history,
        'attendance_breakdown': attendance_breakdown,
        'leave_stats': leave_stats,
        'complaint_stats': complaint_stats,
    }
    return render(request, 'evaluation/civil_servant_dashboard.html', context)

@login_required
def profile_view(request):
    """View civil servant profile"""
    try:
        civil_servant = request.user.civilservant
    except CivilServant.DoesNotExist:
        messages.error(request, "No profile found.")
        return redirect('dashboard')
    
    context = {'civil_servant': civil_servant}
    return render(request, 'evaluation/profile.html', context)

@login_required
def attendance_list(request):
    """List attendance records - Admin sees all, Employee sees own"""
    # Check if user is admin or employee
    if is_admin(request.user):
        # Admin can see all attendance records
        attendances = Attendance.objects.select_related('civil_servant').order_by('-date')
    else:
        # Employee can only see their own attendance
        civil_servant = get_civil_servant_or_403(request.user)
        if not civil_servant:
            messages.error(request, "No civil servant profile found.")
            return redirect('dashboard')
        attendances = Attendance.objects.filter(civil_servant=civil_servant).order_by('-date')
    
    # Search (only for admin)
    search_query = request.GET.get('search', '')
    if search_query and is_admin(request.user):
        attendances = attendances.filter(
            Q(civil_servant__employee_id__icontains=search_query) |
            Q(civil_servant__user__first_name__icontains=search_query) |
            Q(civil_servant__user__last_name__icontains=search_query)
        )
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        attendances = attendances.filter(status=status_filter)
    
    # Filter by date range
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        attendances = attendances.filter(date__gte=date_from)
    if date_to:
        attendances = attendances.filter(date__lte=date_to)
    
    attendances = attendances[:100]
    
    context = {
        'attendances': attendances,
        'search_query': search_query,
        'status_filter': status_filter,
        'date_from': date_from,
        'date_to': date_to,
    }
    return render(request, 'evaluation/attendance_list.html', context)

@login_required
@user_passes_test(is_admin)
def export_attendance(request):
    """Export attendance to Excel"""
    attendances = Attendance.objects.select_related('civil_servant').order_by('-date')[:1000]
    return export_attendance_excel(attendances)

@login_required
def performance_list(request):
    """List performance evaluations - Admin sees all, Employee sees own"""
    # Check if user is admin or employee
    if is_admin(request.user):
        # Admin can see all performance records
        performances = Performance.objects.select_related('civil_servant', 'evaluated_by').order_by('-created_at')
    else:
        # Employee can only see their own performance
        civil_servant = get_civil_servant_or_403(request.user)
        if not civil_servant:
            messages.error(request, "No civil servant profile found.")
            return redirect('dashboard')
        performances = Performance.objects.filter(civil_servant=civil_servant).select_related('evaluated_by').order_by('-created_at')
    
    # Search (only for admin)
    search_query = request.GET.get('search', '')
    if search_query and is_admin(request.user):
        performances = performances.filter(
            Q(civil_servant__employee_id__icontains=search_query) |
            Q(civil_servant__user__first_name__icontains=search_query) |
            Q(civil_servant__user__last_name__icontains=search_query)
        )
    
    performances = performances[:100]
    
    context = {
        'performances': performances,
        'search_query': search_query,
    }
    return render(request, 'evaluation/performance_list.html', context)

@login_required
@user_passes_test(is_admin)
def export_performance(request):
    """Export performance to Excel"""
    performances = Performance.objects.select_related('civil_servant').order_by('-created_at')[:1000]
    return export_performance_excel(performances)

@login_required
def complaint_list(request):
    """List complaints with search"""
    if request.user.is_staff:
        complaints = Complaint.objects.select_related('civil_servant').order_by('-filed_date')
    else:
        try:
            civil_servant = request.user.civilservant
            complaints = Complaint.objects.filter(civil_servant=civil_servant).order_by('-filed_date')
        except CivilServant.DoesNotExist:
            complaints = []
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query and request.user.is_staff:
        complaints = complaints.filter(
            Q(complaint_id__icontains=search_query) |
            Q(civil_servant__employee_id__icontains=search_query) |
            Q(complainant_name__icontains=search_query)
        )
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    
    context = {
        'complaints': complaints,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    return render(request, 'evaluation/complaint_list.html', context)

@login_required
@user_passes_test(is_admin)
def promotion_list(request):
    """List promotion records"""
    promotions = Promotion.objects.select_related('civil_servant').order_by('-created_at')
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        promotions = promotions.filter(
            Q(civil_servant__employee_id__icontains=search_query) |
            Q(civil_servant__user__first_name__icontains=search_query) |
            Q(civil_servant__user__last_name__icontains=search_query)
        )
    
    context = {
        'promotions': promotions,
        'search_query': search_query,
    }
    return render(request, 'evaluation/promotion_list.html', context)

@login_required
@user_passes_test(is_admin)
def employee_list(request):
    """List all employees with search"""
    employees = CivilServant.objects.select_related('user', 'department').filter(is_active=True)
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        employees = employees.filter(
            Q(employee_id__icontains=search_query) |
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(department__name__icontains=search_query)
        )
    
    # Filter by department
    dept_filter = request.GET.get('department', '')
    if dept_filter:
        employees = employees.filter(department_id=dept_filter)
    
    departments = Department.objects.all()
    
    context = {
        'employees': employees,
        'departments': departments,
        'search_query': search_query,
        'dept_filter': dept_filter,
    }
    return render(request, 'evaluation/employee_list.html', context)

@login_required
def employee_detail(request, employee_id):
    """Detailed view of employee - Admin sees all, Employee sees own"""
    civil_servant = get_object_or_404(CivilServant, employee_id=employee_id)
    
    # Check permissions: Admin can view all, Employee can only view own profile
    if not is_admin(request.user):
        user_civil_servant = get_civil_servant_or_403(request.user)
        if not user_civil_servant or user_civil_servant.employee_id != employee_id:
            messages.error(request, "You don't have permission to view this profile.")
            return redirect('dashboard')
    
    # Calculate scores
    score_data = calculate_final_score(civil_servant)
    
    # Get attendance report
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    attendance_report = generate_attendance_report(civil_servant, start_date, end_date)
    
    # Get records
    attendances = Attendance.objects.filter(civil_servant=civil_servant).order_by('-date')[:30]
    performances = Performance.objects.filter(civil_servant=civil_servant).order_by('-created_at')
    complaints = Complaint.objects.filter(civil_servant=civil_servant).order_by('-filed_date')
    promotions = Promotion.objects.filter(civil_servant=civil_servant).order_by('-created_at')
    leave_applications = LeaveApplication.objects.filter(civil_servant=civil_servant).order_by('-applied_date')
    
    context = {
        'civil_servant': civil_servant,
        'score_data': score_data,
        'attendance_report': attendance_report,
        'attendances': attendances,
        'performances': performances,
        'complaints': complaints,
        'promotions': promotions,
        'leave_applications': leave_applications,
    }
    return render(request, 'evaluation/employee_detail.html', context)

@login_required
def export_employee_pdf(request, employee_id):
    """Export employee report as PDF - Admin or own profile"""
    civil_servant = get_object_or_404(CivilServant, employee_id=employee_id)
    
    # Check permissions
    if not is_admin(request.user):
        user_civil_servant = get_civil_servant_or_403(request.user)
        if not user_civil_servant or user_civil_servant.employee_id != employee_id:
            messages.error(request, "You don't have permission to export this profile.")
            return redirect('dashboard')
    
    score_data = calculate_final_score(civil_servant)
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    attendance_report = generate_attendance_report(civil_servant, start_date, end_date)
    
    return export_employee_report_pdf(civil_servant, score_data, attendance_report)

# Leave Application Views
@login_required
def leave_application_list(request):
    """List leave applications"""
    if request.user.is_staff:
        leaves = LeaveApplication.objects.select_related('civil_servant', 'approved_by').order_by('-applied_date')
    else:
        try:
            civil_servant = request.user.civilservant
            leaves = LeaveApplication.objects.filter(civil_servant=civil_servant).order_by('-applied_date')
        except CivilServant.DoesNotExist:
            leaves = []
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        leaves = leaves.filter(status=status_filter)
    
    context = {
        'leaves': leaves,
        'status_filter': status_filter,
    }
    return render(request, 'evaluation/leave_list.html', context)

@login_required
def apply_leave(request):
    """Apply for leave"""
    try:
        civil_servant = request.user.civilservant
    except CivilServant.DoesNotExist:
        messages.error(request, "No civil servant profile found.")
        return redirect('dashboard')
    
    if request.method == 'POST':
        leave_type = request.POST.get('leave_type')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        reason = request.POST.get('reason')
        
        LeaveApplication.objects.create(
            civil_servant=civil_servant,
            leave_type=leave_type,
            start_date=start_date,
            end_date=end_date,
            reason=reason,
            status='pending'
        )
        
        messages.success(request, "Leave application submitted successfully!")
        return redirect('leave_list')
    
    return render(request, 'evaluation/apply_leave.html')

@login_required
@user_passes_test(is_admin)
def approve_leave(request, leave_id):
    """Approve or reject leave application"""
    from .notifications import send_leave_status_notification
    from django.utils import timezone
    
    leave = get_object_or_404(LeaveApplication, id=leave_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        remarks = request.POST.get('remarks', '')
        
        if action == 'approve':
            leave.status = 'approved'
            leave.approved_by = request.user
            leave.remarks = remarks
            leave.processed_date = timezone.now()
            leave.save()
            messages.success(request, "Leave application approved successfully!")
        elif action == 'reject':
            leave.status = 'rejected'
            leave.approved_by = request.user
            leave.remarks = remarks
            leave.processed_date = timezone.now()
            leave.save()
            messages.success(request, "Leave application rejected!")
        else:
            messages.error(request, f"Invalid action: {action}")
            return redirect('approve_leave', leave_id=leave_id)
        
        # Send email notification
        try:
            send_leave_status_notification(leave)
        except Exception as e:
            # Don't fail if email sending fails
            print(f"Email notification failed: {e}")
        
        return redirect('leave_list')
    
    context = {'leave': leave}
    return render(request, 'evaluation/approve_leave.html', context)


@login_required
def logout_view(request):
    """Logout view"""
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')


# CRUD Views for Employee
@login_required
@user_passes_test(is_admin)
def employee_add(request):
    """Add new employee"""
    from .forms import CivilServantForm
    
    if request.method == 'POST':
        form = CivilServantForm(request.POST, request.FILES)
        if form.is_valid():
            # Create user first
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                password=form.cleaned_data['password']
            )
            
            # Create civil servant
            civil_servant = form.save(commit=False)
            civil_servant.user = user
            civil_servant.save()
            
            messages.success(request, f"Employee {civil_servant.employee_id} added successfully!")
            return redirect('employee_detail', employee_id=civil_servant.employee_id)
    else:
        form = CivilServantForm()
    
    return render(request, 'evaluation/employee_form.html', {'form': form, 'action': 'Add'})

@login_required
@user_passes_test(is_admin)
def employee_edit(request, employee_id):
    """Edit employee"""
    from .forms import CivilServantForm
    
    civil_servant = get_object_or_404(CivilServant, employee_id=employee_id)
    
    if request.method == 'POST':
        form = CivilServantForm(request.POST, request.FILES, instance=civil_servant)
        if form.is_valid():
            # Update user
            user = civil_servant.user
            user.username = form.cleaned_data['username']
            user.email = form.cleaned_data['email']
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            if form.cleaned_data['password']:
                user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Update civil servant
            form.save()
            
            messages.success(request, f"Employee {civil_servant.employee_id} updated successfully!")
            return redirect('employee_detail', employee_id=civil_servant.employee_id)
    else:
        form = CivilServantForm(instance=civil_servant)
    
    return render(request, 'evaluation/employee_form.html', {
        'form': form, 
        'action': 'Edit', 
        'employee': civil_servant
    })

@login_required
@user_passes_test(is_admin)
def employee_delete(request, employee_id):
    """Delete employee"""
    civil_servant = get_object_or_404(CivilServant, employee_id=employee_id)
    
    if request.method == 'POST':
        user = civil_servant.user
        civil_servant.delete()
        user.delete()
        messages.success(request, f"Employee {employee_id} deleted successfully!")
        return redirect('employee_list')
    
    return render(request, 'evaluation/employee_confirm_delete.html', {'employee': civil_servant})

# CRUD Views for Attendance
@login_required
@user_passes_test(is_admin)
def attendance_add(request):
    """Add attendance record"""
    from .forms import AttendanceForm
    
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Attendance record added successfully!")
            return redirect('attendance_list')
    else:
        form = AttendanceForm()
    
    return render(request, 'evaluation/attendance_form.html', {'form': form, 'action': 'Add'})

@login_required
@user_passes_test(is_admin)
def attendance_edit(request, attendance_id):
    """Edit attendance record"""
    from .forms import AttendanceForm
    
    attendance = get_object_or_404(Attendance, id=attendance_id)
    
    if request.method == 'POST':
        form = AttendanceForm(request.POST, instance=attendance)
        if form.is_valid():
            form.save()
            messages.success(request, "Attendance record updated successfully!")
            return redirect('attendance_list')
    else:
        form = AttendanceForm(instance=attendance)
    
    return render(request, 'evaluation/attendance_form.html', {
        'form': form, 
        'action': 'Edit',
        'attendance': attendance
    })

@login_required
@user_passes_test(is_admin)
def attendance_delete(request, attendance_id):
    """Delete attendance record"""
    attendance = get_object_or_404(Attendance, id=attendance_id)
    
    if request.method == 'POST':
        attendance.delete()
        messages.success(request, "Attendance record deleted successfully!")
        return redirect('attendance_list')
    
    return render(request, 'evaluation/attendance_confirm_delete.html', {'attendance': attendance})

# CRUD Views for Performance
@login_required
@user_passes_test(is_admin)
def performance_add(request):
    """Add performance evaluation"""
    from .forms import PerformanceForm
    
    if request.method == 'POST':
        form = PerformanceForm(request.POST)
        if form.is_valid():
            performance = form.save(commit=False)
            performance.evaluated_by = request.user
            performance.save()
            messages.success(request, "Performance evaluation added successfully!")
            return redirect('performance_list')
    else:
        form = PerformanceForm()
    
    return render(request, 'evaluation/performance_form.html', {'form': form, 'action': 'Add'})

@login_required
@user_passes_test(is_admin)
def performance_edit(request, performance_id):
    """Edit performance evaluation"""
    from .forms import PerformanceForm
    
    performance = get_object_or_404(Performance, id=performance_id)
    
    if request.method == 'POST':
        form = PerformanceForm(request.POST, instance=performance)
        if form.is_valid():
            form.save()
            messages.success(request, "Performance evaluation updated successfully!")
            return redirect('performance_list')
    else:
        form = PerformanceForm(instance=performance)
    
    return render(request, 'evaluation/performance_form.html', {
        'form': form, 
        'action': 'Edit',
        'performance': performance
    })

@login_required
@user_passes_test(is_admin)
def performance_delete(request, performance_id):
    """Delete performance evaluation"""
    performance = get_object_or_404(Performance, id=performance_id)
    
    if request.method == 'POST':
        performance.delete()
        messages.success(request, "Performance evaluation deleted successfully!")
        return redirect('performance_list')
    
    return render(request, 'evaluation/performance_confirm_delete.html', {'performance': performance})

# CRUD Views for Complaint
@login_required
@user_passes_test(is_admin)
def complaint_add(request):
    """Add complaint"""
    from .forms import ComplaintForm
    
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Complaint added successfully!")
            return redirect('complaint_list')
    else:
        form = ComplaintForm()
    
    return render(request, 'evaluation/complaint_form.html', {'form': form, 'action': 'Add'})

@login_required
@user_passes_test(is_admin)
def complaint_edit(request, complaint_id):
    """Edit complaint"""
    from .forms import ComplaintForm
    
    complaint = get_object_or_404(Complaint, id=complaint_id)
    
    if request.method == 'POST':
        form = ComplaintForm(request.POST, instance=complaint)
        if form.is_valid():
            form.save()
            messages.success(request, "Complaint updated successfully!")
            return redirect('complaint_list')
    else:
        form = ComplaintForm(instance=complaint)
    
    return render(request, 'evaluation/complaint_form.html', {
        'form': form, 
        'action': 'Edit',
        'complaint': complaint
    })

@login_required
@user_passes_test(is_admin)
def complaint_delete(request, complaint_id):
    """Delete complaint"""
    complaint = get_object_or_404(Complaint, id=complaint_id)
    
    if request.method == 'POST':
        complaint.delete()
        messages.success(request, "Complaint deleted successfully!")
        return redirect('complaint_list')
    
    return render(request, 'evaluation/complaint_confirm_delete.html', {'complaint': complaint})


# CRUD Views for Promotion
@login_required
@user_passes_test(is_admin)
def promotion_detail(request, promotion_id):
    """View promotion details"""
    promotion = get_object_or_404(Promotion, id=promotion_id)
    
    # Get employee details
    civil_servant = promotion.civil_servant
    score_data = calculate_final_score(civil_servant)
    
    # Get years of service
    years_of_service = (datetime.now().date() - civil_servant.joining_date).days / 365
    
    context = {
        'promotion': promotion,
        'civil_servant': civil_servant,
        'score_data': score_data,
        'years_of_service': years_of_service,
    }
    return render(request, 'evaluation/promotion_detail.html', context)

@login_required
@user_passes_test(is_admin)
def promotion_add(request):
    """Add promotion record"""
    from .forms import PromotionForm
    
    if request.method == 'POST':
        form = PromotionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Promotion record added successfully!")
            return redirect('promotion_list')
    else:
        # Pre-fill with employee data if employee_id provided
        employee_id = request.GET.get('employee_id')
        initial_data = {}
        if employee_id:
            try:
                civil_servant = CivilServant.objects.get(employee_id=employee_id)
                score_data = calculate_final_score(civil_servant)
                is_eligible, msg = check_promotion_eligibility(civil_servant)
                
                initial_data = {
                    'civil_servant': civil_servant,
                    'current_designation': civil_servant.designation,
                    'eligibility_score': score_data['final_score'],
                    'is_eligible': is_eligible,
                }
            except CivilServant.DoesNotExist:
                pass
        
        form = PromotionForm(initial=initial_data)
    
    return render(request, 'evaluation/promotion_form.html', {'form': form, 'action': 'Add'})

@login_required
@user_passes_test(is_admin)
def promotion_edit(request, promotion_id):
    """Edit promotion record"""
    from .forms import PromotionForm
    
    promotion = get_object_or_404(Promotion, id=promotion_id)
    
    if request.method == 'POST':
        form = PromotionForm(request.POST, instance=promotion)
        if form.is_valid():
            form.save()
            messages.success(request, "Promotion record updated successfully!")
            return redirect('promotion_detail', promotion_id=promotion.id)
    else:
        form = PromotionForm(instance=promotion)
    
    return render(request, 'evaluation/promotion_form.html', {
        'form': form, 
        'action': 'Edit',
        'promotion': promotion
    })

@login_required
@user_passes_test(is_admin)
def promotion_delete(request, promotion_id):
    """Delete promotion record"""
    promotion = get_object_or_404(Promotion, id=promotion_id)
    
    if request.method == 'POST':
        promotion.delete()
        messages.success(request, "Promotion record deleted successfully!")
        return redirect('promotion_list')
    
    return render(request, 'evaluation/promotion_confirm_delete.html', {'promotion': promotion})

@login_required
@user_passes_test(is_admin)
def check_promotion_eligibility_view(request, employee_id):
    """Check and create promotion eligibility record"""
    civil_servant = get_object_or_404(CivilServant, employee_id=employee_id)
    
    # Calculate eligibility
    score_data = calculate_final_score(civil_servant)
    is_eligible, msg = check_promotion_eligibility(civil_servant)
    
    # Create promotion record
    promotion = Promotion.objects.create(
        civil_servant=civil_servant,
        current_designation=civil_servant.designation,
        proposed_designation=f"Senior {civil_servant.designation}",
        eligibility_score=score_data['final_score'],
        is_eligible=is_eligible,
        remarks=msg
    )
    
    messages.success(request, f"Promotion eligibility checked for {civil_servant.employee_id}")
    return redirect('promotion_detail', promotion_id=promotion.id)


# Department Management Views
@login_required
@user_passes_test(is_admin)
def department_list(request):
    """List all departments with hierarchy"""
    # Get parent departments (departments without parent)
    parent_departments = Department.objects.filter(parent_department__isnull=True).prefetch_related('sub_departments')
    
    # Get all departments for search/filter
    all_departments = Department.objects.all().select_related('parent_department')
    
    context = {
        'parent_departments': parent_departments,
        'all_departments': all_departments,
        'total_departments': all_departments.count(),
        'parent_count': parent_departments.count(),
        'sub_count': all_departments.filter(parent_department__isnull=False).count(),
    }
    return render(request, 'evaluation/department_list.html', context)

@login_required
@user_passes_test(is_admin)
def department_create(request):
    """Create new department or sub-department"""
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        description = request.POST.get('description', '')
        parent_id = request.POST.get('parent_department')
        
        try:
            department = Department.objects.create(
                name=name,
                code=code.upper(),
                description=description,
                parent_department_id=parent_id if parent_id else None
            )
            messages.success(request, f'Department "{department.name}" created successfully!')
            return redirect('department_list')
        except Exception as e:
            messages.error(request, f'Error creating department: {str(e)}')
    
    parent_departments = Department.objects.filter(parent_department__isnull=True)
    return render(request, 'evaluation/department_form.html', {
        'parent_departments': parent_departments,
        'is_edit': False
    })

@login_required
@user_passes_test(is_admin)
def department_edit(request, pk):
    """Edit existing department"""
    department = get_object_or_404(Department, pk=pk)
    
    if request.method == 'POST':
        department.name = request.POST.get('name')
        department.code = request.POST.get('code').upper()
        department.description = request.POST.get('description', '')
        parent_id = request.POST.get('parent_department')
        
        # Prevent circular reference
        if parent_id and int(parent_id) == department.id:
            messages.error(request, 'A department cannot be its own parent!')
            return redirect('department_edit', pk=pk)
        
        # Prevent setting a sub-department as parent
        if parent_id:
            parent = Department.objects.get(id=parent_id)
            if parent.parent_department == department:
                messages.error(request, 'Cannot create circular reference!')
                return redirect('department_edit', pk=pk)
        
        try:
            department.parent_department_id = parent_id if parent_id else None
            department.save()
            messages.success(request, f'Department "{department.name}" updated successfully!')
            return redirect('department_list')
        except Exception as e:
            messages.error(request, f'Error updating department: {str(e)}')
    
    # Get potential parent departments (exclude self and its sub-departments)
    parent_departments = Department.objects.filter(parent_department__isnull=True).exclude(id=department.id)
    
    return render(request, 'evaluation/department_form.html', {
        'department': department,
        'parent_departments': parent_departments,
        'is_edit': True
    })

@login_required
@user_passes_test(is_admin)
def department_delete(request, pk):
    """Delete department"""
    department = get_object_or_404(Department, pk=pk)
    
    if request.method == 'POST':
        # Check if department has employees
        employee_count = department.civilservant_set.count()
        if employee_count > 0:
            messages.error(request, f'Cannot delete department with {employee_count} employee(s). Reassign employees first.')
            return redirect('department_list')
        
        # Check if department has sub-departments
        if department.sub_departments.exists():
            messages.error(request, 'Cannot delete department with sub-departments. Delete sub-departments first.')
            return redirect('department_list')
        
        dept_name = department.name
        department.delete()
        messages.success(request, f'Department "{dept_name}" deleted successfully!')
        return redirect('department_list')
    
    return render(request, 'evaluation/department_confirm_delete.html', {
        'department': department,
        'employee_count': department.civilservant_set.count(),
        'sub_dept_count': department.sub_departments.count()
    })

@login_required
@user_passes_test(is_admin)
def department_detail(request, pk):
    """View department details with employees and sub-departments"""
    department = get_object_or_404(Department, pk=pk)
    
    # Get employees in this department
    employees = department.civilservant_set.all().select_related('user')
    
    # Get sub-departments
    sub_departments = department.sub_departments.all()
    
    # Get all employees including from sub-departments
    all_employees = department.get_all_employees()
    
    context = {
        'department': department,
        'employees': employees,
        'sub_departments': sub_departments,
        'all_employees': all_employees,
        'direct_employee_count': employees.count(),
        'total_employee_count': all_employees.count(),
        'sub_dept_count': sub_departments.count(),
    }
    return render(request, 'evaluation/department_detail.html', context)


# ========================================
# Payroll Management Views
# ========================================

from .models import Payroll, SalaryStructure, PayrollHistory
from .payroll_utils import (
    generate_monthly_payroll, generate_bulk_payroll, 
    process_payroll, mark_payroll_paid, get_payroll_summary
)
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from io import BytesIO
import calendar

@login_required
@user_passes_test(is_admin)
def payroll_list(request):
    """List all payrolls with filters"""
    # Get filter parameters
    month = request.GET.get('month', datetime.now().month)
    year = request.GET.get('year', datetime.now().year)
    status = request.GET.get('status', '')
    employee_id = request.GET.get('employee_id', '')
    
    # Base queryset
    payrolls = Payroll.objects.select_related('civil_servant', 'generated_by').all()
    
    # Apply filters
    if month:
        payrolls = payrolls.filter(month=int(month))
    if year:
        payrolls = payrolls.filter(year=int(year))
    if status:
        payrolls = payrolls.filter(status=status)
    if employee_id:
        payrolls = payrolls.filter(civil_servant__employee_id__icontains=employee_id)
    
    # Get summary
    summary = get_payroll_summary(int(month), int(year)) if month and year else None
    
    # Generate month/year options
    months = [(i, calendar.month_name[i]) for i in range(1, 13)]
    years = range(datetime.now().year - 2, datetime.now().year + 2)
    
    context = {
        'payrolls': payrolls,
        'summary': summary,
        'months': months,
        'years': years,
        'selected_month': int(month),
        'selected_year': int(year),
        'selected_status': status,
        'employee_id': employee_id,
    }
    return render(request, 'evaluation/payroll_list.html', context)

@login_required
@user_passes_test(is_admin)
def payroll_generate(request):
    """Generate payroll for selected month/year"""
    if request.method == 'POST':
        month = int(request.POST.get('month'))
        year = int(request.POST.get('year'))
        department_id = request.POST.get('department')
        
        department = None
        if department_id:
            department = Department.objects.get(id=department_id)
        
        # Generate bulk payroll
        results = generate_bulk_payroll(month, year, request.user, department)
        
        messages.success(request, 
            f"Payroll generated! Success: {results['success']}, "
            f"Already exists: {results['already_exists']}, "
            f"Errors: {results['errors']}")
        
        return redirect('payroll_list')
    
    # GET request - show form
    months = [(i, calendar.month_name[i]) for i in range(1, 13)]
    years = range(datetime.now().year - 1, datetime.now().year + 2)
    departments = Department.objects.filter(parent_department__isnull=True)
    
    context = {
        'months': months,
        'years': years,
        'departments': departments,
        'current_month': datetime.now().month,
        'current_year': datetime.now().year,
    }
    return render(request, 'evaluation/payroll_generate.html', context)

@login_required
def payroll_detail(request, pk):
    """View payroll details"""
    payroll = get_object_or_404(Payroll, pk=pk)
    
    # Check permissions
    if not is_admin(request.user):
        # Employee can only view their own payroll
        if not hasattr(request.user, 'civilservant') or request.user.civilservant != payroll.civil_servant:
            return HttpResponseForbidden("You don't have permission to view this payroll")
    
    # Get history
    history = payroll.history.all()[:10]
    
    context = {
        'payroll': payroll,
        'history': history,
    }
    return render(request, 'evaluation/payroll_detail.html', context)

@login_required
@user_passes_test(is_admin)
def payroll_process(request, pk):
    """Mark payroll as processed"""
    payroll = get_object_or_404(Payroll, pk=pk)
    
    if payroll.status == 'draft':
        process_payroll(payroll, request.user)
        messages.success(request, f'Payroll for {payroll.civil_servant.employee_id} marked as processed')
    else:
        messages.warning(request, 'Payroll is not in draft status')
    
    return redirect('payroll_detail', pk=pk)

@login_required
@user_passes_test(is_admin)
def payroll_mark_paid(request, pk):
    """Mark payroll as paid"""
    payroll = get_object_or_404(Payroll, pk=pk)
    
    if payroll.status == 'processed':
        mark_payroll_paid(payroll, request.user)
        messages.success(request, f'Payroll for {payroll.civil_servant.employee_id} marked as paid')
    else:
        messages.warning(request, 'Payroll must be processed before marking as paid')
    
    return redirect('payroll_detail', pk=pk)

@login_required
def payslip_pdf(request, pk):
    """Generate PDF payslip"""
    payroll = get_object_or_404(Payroll, pk=pk)
    
    # Check permissions
    if not is_admin(request.user):
        if not hasattr(request.user, 'civilservant') or request.user.civilservant != payroll.civil_servant:
            return HttpResponseForbidden("You don't have permission to view this payslip")
    
    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
    
    # Container for elements
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=12,
    )
    
    # Title
    title = Paragraph("SALARY SLIP", title_style)
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # Company/Organization Info
    org_info = Paragraph(
        "<b>Civil Service Evaluation System</b><br/>"
        "Government Organization<br/>"
        f"Payslip for {payroll.get_month_name()} {payroll.year}",
        styles['Normal']
    )
    elements.append(org_info)
    elements.append(Spacer(1, 20))
    
    # Employee Details
    emp_data = [
        ['Employee ID:', payroll.civil_servant.employee_id, 'Name:', payroll.civil_servant.user.get_full_name()],
        ['Designation:', payroll.civil_servant.designation, 'Department:', payroll.civil_servant.department.name if payroll.civil_servant.department else 'N/A'],
        ['Month:', payroll.get_month_name(), 'Year:', str(payroll.year)],
        ['Payment Date:', payroll.paid_at.strftime('%d-%m-%Y') if payroll.paid_at else 'Not Paid', 'Status:', payroll.status.upper()],
    ]
    
    emp_table = Table(emp_data, colWidths=[2*inch, 2*inch, 2*inch, 2*inch])
    emp_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f3f4f6')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.white)
    ]))
    elements.append(emp_table)
    elements.append(Spacer(1, 20))
    
    # Earnings
    elements.append(Paragraph("EARNINGS", heading_style))
    earnings_data = [
        ['Component', 'Amount (₹)'],
        ['Basic Salary', f'{payroll.basic_salary:,.2f}'],
        ['HRA', f'{payroll.hra:,.2f}'],
        ['DA', f'{payroll.da:,.2f}'],
        ['TA', f'{payroll.ta:,.2f}'],
        ['Medical Allowance', f'{payroll.medical_allowance:,.2f}'],
        ['Other Allowances', f'{payroll.other_allowances:,.2f}'],
        ['Performance Bonus', f'{payroll.performance_bonus:,.2f}'],
        ['', ''],
        ['GROSS SALARY', f'{payroll.gross_salary:,.2f}'],
    ]
    
    earnings_table = Table(earnings_data, colWidths=[4*inch, 2*inch])
    earnings_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#dbeafe')),
        ('GRID', (0, 0), (-1, -2), 1, colors.grey),
        ('LINEABOVE', (0, -1), (-1, -1), 2, colors.HexColor('#1e40af')),
    ]))
    elements.append(earnings_table)
    elements.append(Spacer(1, 20))
    
    # Deductions
    elements.append(Paragraph("DEDUCTIONS", heading_style))
    deductions_data = [
        ['Component', 'Amount (₹)'],
        ['Provident Fund (PF)', f'{payroll.pf_deduction:,.2f}'],
        ['Tax', f'{payroll.tax_deduction:,.2f}'],
        ['Attendance Deduction', f'{payroll.attendance_deduction:,.2f}'],
        ['Other Deductions', f'{payroll.other_deductions:,.2f}'],
        ['', ''],
        ['TOTAL DEDUCTIONS', f'{payroll.total_deductions:,.2f}'],
    ]
    
    deductions_table = Table(deductions_data, colWidths=[4*inch, 2*inch])
    deductions_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc2626')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#fee2e2')),
        ('GRID', (0, 0), (-1, -2), 1, colors.grey),
        ('LINEABOVE', (0, -1), (-1, -1), 2, colors.HexColor('#dc2626')),
    ]))
    elements.append(deductions_table)
    elements.append(Spacer(1, 20))
    
    # Net Salary
    net_data = [
        ['NET SALARY (Take Home)', f'₹ {payroll.net_salary:,.2f}'],
    ]
    
    net_table = Table(net_data, colWidths=[4*inch, 2*inch])
    net_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#10b981')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.whitesmoke),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 14),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
    ]))
    elements.append(net_table)
    elements.append(Spacer(1, 30))
    
    # Attendance Info
    if payroll.total_working_days > 0:
        elements.append(Paragraph("ATTENDANCE DETAILS", heading_style))
        attendance_data = [
            ['Total Working Days', str(payroll.total_working_days)],
            ['Days Present', str(payroll.days_present)],
            ['Days Absent', str(payroll.days_absent)],
            ['Days on Leave', str(payroll.days_leave)],
            ['Attendance %', f'{payroll.get_attendance_percentage():.1f}%'],
        ]
        
        attendance_table = Table(attendance_data, colWidths=[4*inch, 2*inch])
        attendance_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f3f4f6')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.white)
        ]))
        elements.append(attendance_table)
        elements.append(Spacer(1, 20))
    
    # Footer
    footer_text = Paragraph(
        "<i>This is a computer-generated payslip and does not require a signature.</i><br/>"
        f"<i>Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}</i>",
        styles['Normal']
    )
    elements.append(Spacer(1, 30))
    elements.append(footer_text)
    
    # Build PDF
    doc.build(elements)
    
    # Get PDF data
    pdf = buffer.getvalue()
    buffer.close()
    
    # Return PDF response
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="payslip_{payroll.civil_servant.employee_id}_{payroll.month}_{payroll.year}.pdf"'
    response.write(pdf)
    
    return response

@login_required
@user_passes_test(is_admin)
def salary_structure_list(request):
    """List all salary structures"""
    structures = SalaryStructure.objects.all()
    
    context = {
        'structures': structures,
    }
    return render(request, 'evaluation/salary_structure_list.html', context)

@login_required
@user_passes_test(is_admin)
def salary_structure_create(request):
    """Create new salary structure"""
    if request.method == 'POST':
        try:
            SalaryStructure.objects.create(
                designation=request.POST.get('designation'),
                basic_salary=request.POST.get('basic_salary'),
                hra=request.POST.get('hra'),
                da=request.POST.get('da'),
                ta=request.POST.get('ta'),
                medical_allowance=request.POST.get('medical_allowance', 0),
                other_allowances=request.POST.get('other_allowances', 0),
                pf_percentage=request.POST.get('pf_percentage', 12),
                tax_percentage=request.POST.get('tax_percentage', 0),
                performance_bonus_enabled=request.POST.get('performance_bonus_enabled') == 'on',
                bonus_percentage=request.POST.get('bonus_percentage', 10),
                per_day_deduction=request.POST.get('per_day_deduction'),
            )
            messages.success(request, 'Salary structure created successfully!')
            return redirect('salary_structure_list')
        except Exception as e:
            messages.error(request, f'Error creating salary structure: {str(e)}')
    
    return render(request, 'evaluation/salary_structure_form.html', {'is_edit': False})

@login_required
@user_passes_test(is_admin)
def salary_structure_edit(request, pk):
    """Edit salary structure"""
    structure = get_object_or_404(SalaryStructure, pk=pk)
    
    if request.method == 'POST':
        try:
            structure.designation = request.POST.get('designation')
            structure.basic_salary = request.POST.get('basic_salary')
            structure.hra = request.POST.get('hra')
            structure.da = request.POST.get('da')
            structure.ta = request.POST.get('ta')
            structure.medical_allowance = request.POST.get('medical_allowance', 0)
            structure.other_allowances = request.POST.get('other_allowances', 0)
            structure.pf_percentage = request.POST.get('pf_percentage', 12)
            structure.tax_percentage = request.POST.get('tax_percentage', 0)
            structure.performance_bonus_enabled = request.POST.get('performance_bonus_enabled') == 'on'
            structure.bonus_percentage = request.POST.get('bonus_percentage', 10)
            structure.per_day_deduction = request.POST.get('per_day_deduction')
            structure.save()
            
            messages.success(request, 'Salary structure updated successfully!')
            return redirect('salary_structure_list')
        except Exception as e:
            messages.error(request, f'Error updating salary structure: {str(e)}')
    
    context = {
        'structure': structure,
        'is_edit': True,
    }
    return render(request, 'evaluation/salary_structure_form.html', context)

@login_required
def my_payslips(request):
    """Employee view their own payslips"""
    if not hasattr(request.user, 'civilservant'):
        messages.error(request, 'No employee profile found')
        return redirect('dashboard')
    
    payrolls = Payroll.objects.filter(
        civil_servant=request.user.civilservant
    ).order_by('-year', '-month')
    
    context = {
        'payrolls': payrolls,
    }
    return render(request, 'evaluation/my_payslips.html', context)
