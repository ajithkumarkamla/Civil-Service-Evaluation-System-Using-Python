from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    
    # Attendance
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/add/', views.attendance_add, name='attendance_add'),
    path('attendance/<int:attendance_id>/edit/', views.attendance_edit, name='attendance_edit'),
    path('attendance/<int:attendance_id>/delete/', views.attendance_delete, name='attendance_delete'),
    path('attendance/export/', views.export_attendance, name='export_attendance'),
    
    # Performance
    path('performance/', views.performance_list, name='performance_list'),
    path('performance/add/', views.performance_add, name='performance_add'),
    path('performance/<int:performance_id>/edit/', views.performance_edit, name='performance_edit'),
    path('performance/<int:performance_id>/delete/', views.performance_delete, name='performance_delete'),
    path('performance/export/', views.export_performance, name='export_performance'),
    
    # Complaints
    path('complaints/', views.complaint_list, name='complaint_list'),
    path('complaints/add/', views.complaint_add, name='complaint_add'),
    path('complaints/<int:complaint_id>/edit/', views.complaint_edit, name='complaint_edit'),
    path('complaints/<int:complaint_id>/delete/', views.complaint_delete, name='complaint_delete'),
    
    # Promotions
    path('promotions/', views.promotion_list, name='promotion_list'),
    path('promotions/add/', views.promotion_add, name='promotion_add'),
    path('promotions/<int:promotion_id>/', views.promotion_detail, name='promotion_detail'),
    path('promotions/<int:promotion_id>/edit/', views.promotion_edit, name='promotion_edit'),
    path('promotions/<int:promotion_id>/delete/', views.promotion_delete, name='promotion_delete'),
    path('promotions/check/<str:employee_id>/', views.check_promotion_eligibility_view, name='check_promotion_eligibility'),
    
    # Employees
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/add/', views.employee_add, name='employee_add'),
    path('employees/<str:employee_id>/', views.employee_detail, name='employee_detail'),
    path('employees/<str:employee_id>/edit/', views.employee_edit, name='employee_edit'),
    path('employees/<str:employee_id>/delete/', views.employee_delete, name='employee_delete'),
    path('employees/<str:employee_id>/export-pdf/', views.export_employee_pdf, name='export_employee_pdf'),
    
    # Leave Applications
    path('leaves/', views.leave_application_list, name='leave_list'),
    path('leaves/apply/', views.apply_leave, name='apply_leave'),
    path('leaves/<int:leave_id>/approve/', views.approve_leave, name='approve_leave'),
    
    # Departments
    path('departments/', views.department_list, name='department_list'),
    path('departments/add/', views.department_create, name='department_create'),
    path('departments/<int:pk>/', views.department_detail, name='department_detail'),
    path('departments/<int:pk>/edit/', views.department_edit, name='department_edit'),
    path('departments/<int:pk>/delete/', views.department_delete, name='department_delete'),
    
    # Payroll
    path('payroll/', views.payroll_list, name='payroll_list'),
    path('payroll/generate/', views.payroll_generate, name='payroll_generate'),
    path('payroll/<int:pk>/', views.payroll_detail, name='payroll_detail'),
    path('payroll/<int:pk>/process/', views.payroll_process, name='payroll_process'),
    path('payroll/<int:pk>/mark-paid/', views.payroll_mark_paid, name='payroll_mark_paid'),
    path('payroll/<int:pk>/payslip/', views.payslip_pdf, name='payslip_pdf'),
    path('my-payslips/', views.my_payslips, name='my_payslips'),
    
    # Salary Structure
    path('salary-structure/', views.salary_structure_list, name='salary_structure_list'),
    path('salary-structure/add/', views.salary_structure_create, name='salary_structure_create'),
    path('salary-structure/<int:pk>/edit/', views.salary_structure_edit, name='salary_structure_edit'),
]
