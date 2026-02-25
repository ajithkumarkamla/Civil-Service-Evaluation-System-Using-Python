from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string


def send_leave_status_notification(leave_application):
    """Send email notification when leave status changes"""
    subject = f'Leave Application {leave_application.get_status_display()}'
    
    context = {
        'employee_name': leave_application.civil_servant.user.get_full_name(),
        'leave_type': leave_application.get_leave_type_display(),
        'start_date': leave_application.start_date,
        'end_date': leave_application.end_date,
        'status': leave_application.get_status_display(),
        'remarks': leave_application.remarks,
    }
    
    message = f"""
Dear {context['employee_name']},

Your leave application has been {context['status'].lower()}.

Leave Details:
- Type: {context['leave_type']}
- From: {context['start_date']}
- To: {context['end_date']}
- Status: {context['status']}

{f"Remarks: {context['remarks']}" if context['remarks'] else ""}

Thank you,
Civil Service Evaluation System
"""
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@civilservice.gov',
            [leave_application.civil_servant.user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False


def send_performance_review_notification(performance):
    """Send email notification when performance review is completed"""
    subject = 'New Performance Review Available'
    
    employee_name = performance.civil_servant.user.get_full_name()
    
    message = f"""
Dear {employee_name},

A new performance review has been completed for you.

Review Details:
- Rating: {performance.rating}/10
- Period: {performance.evaluation_period_start} to {performance.evaluation_period_end}
- Evaluated By: {performance.evaluated_by.get_full_name() if performance.evaluated_by else 'N/A'}

Comments: {performance.comments if performance.comments else 'No comments'}

Please log in to view your complete performance review.

Thank you,
Civil Service Evaluation System
"""
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@civilservice.gov',
            [performance.civil_servant.user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False


def send_promotion_eligibility_notification(civil_servant, is_eligible, message):
    """Send email notification about promotion eligibility"""
    subject = 'Promotion Eligibility Update'
    
    employee_name = civil_servant.user.get_full_name()
    
    email_message = f"""
Dear {employee_name},

Your promotion eligibility status has been updated.

Status: {'Eligible' if is_eligible else 'Not Eligible'}

{message}

Please log in to view more details.

Thank you,
Civil Service Evaluation System
"""
    
    try:
        send_mail(
            subject,
            email_message,
            settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@civilservice.gov',
            [civil_servant.user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False


def send_complaint_status_notification(complaint):
    """Send email notification when complaint status changes"""
    subject = f'Complaint Status Update - {complaint.complaint_id}'
    
    employee_name = complaint.civil_servant.user.get_full_name()
    
    message = f"""
Dear {employee_name},

Your complaint status has been updated.

Complaint ID: {complaint.complaint_id}
Status: {complaint.get_status_display()}

{f"Resolution: {complaint.resolution}" if complaint.resolution else ""}

Please log in to view complete details.

Thank you,
Civil Service Evaluation System
"""
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@civilservice.gov',
            [complaint.civil_servant.user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False
