from django.http import HttpResponse
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from datetime import datetime
import io

def export_attendance_excel(attendances, employee_name=None):
    """Export attendance records to Excel"""
    output = io.BytesIO()
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = 'Attendance Report'
    
    # Header styling
    header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=12)
    
    # Title
    title = f'Attendance Report - {employee_name}' if employee_name else 'Attendance Report'
    worksheet.merge_cells('A1:E1')
    worksheet['A1'] = title
    worksheet['A1'].font = Font(bold=True, size=14)
    worksheet['A1'].alignment = Alignment(horizontal='center')
    
    # Headers
    headers = ['Employee ID', 'Employee Name', 'Date', 'Status', 'Remarks']
    for col, header in enumerate(headers, start=1):
        cell = worksheet.cell(row=3, column=col)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')
    
    # Data
    for row, attendance in enumerate(attendances, start=4):
        worksheet.cell(row=row, column=1, value=attendance.civil_servant.employee_id)
        worksheet.cell(row=row, column=2, value=attendance.civil_servant.user.get_full_name())
        worksheet.cell(row=row, column=3, value=attendance.date.strftime('%Y-%m-%d'))
        worksheet.cell(row=row, column=4, value=attendance.get_status_display())
        worksheet.cell(row=row, column=5, value=attendance.remarks or '-')
    
    # Adjust column widths
    worksheet.column_dimensions['A'].width = 15
    worksheet.column_dimensions['B'].width = 25
    worksheet.column_dimensions['C'].width = 15
    worksheet.column_dimensions['D'].width = 15
    worksheet.column_dimensions['E'].width = 30
    
    workbook.save(output)
    output.seek(0)
    
    response = HttpResponse(
        output.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=attendance_report_{datetime.now().strftime("%Y%m%d")}.xlsx'
    return response

def export_performance_excel(performances):
    """Export performance records to Excel"""
    output = io.BytesIO()
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = 'Performance Report'
    
    # Header styling
    header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=12)
    
    # Title
    worksheet.merge_cells('A1:F1')
    worksheet['A1'] = 'Performance Evaluation Report'
    worksheet['A1'].font = Font(bold=True, size=14)
    worksheet['A1'].alignment = Alignment(horizontal='center')
    
    # Headers
    headers = ['Employee ID', 'Employee Name', 'Period Start', 'Period End', 'Rating', 'Comments']
    for col, header in enumerate(headers, start=1):
        cell = worksheet.cell(row=3, column=col)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')
    
    # Data
    for row, perf in enumerate(performances, start=4):
        worksheet.cell(row=row, column=1, value=perf.civil_servant.employee_id)
        worksheet.cell(row=row, column=2, value=perf.civil_servant.user.get_full_name())
        worksheet.cell(row=row, column=3, value=perf.evaluation_period_start.strftime('%Y-%m-%d'))
        worksheet.cell(row=row, column=4, value=perf.evaluation_period_end.strftime('%Y-%m-%d'))
        worksheet.cell(row=row, column=5, value=perf.rating)
        worksheet.cell(row=row, column=6, value=perf.comments)
    
    # Adjust column widths
    for col in ['A', 'B', 'C', 'D', 'E', 'F']:
        worksheet.column_dimensions[col].width = 20
    
    workbook.save(output)
    output.seek(0)
    
    response = HttpResponse(
        output.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=performance_report_{datetime.now().strftime("%Y%m%d")}.xlsx'
    return response

def export_employee_report_pdf(civil_servant, score_data, attendance_report):
    """Generate PDF report for individual employee"""
    from reportlab.platypus import Image
    from reportlab.lib.utils import ImageReader
    import os
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#366092'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    elements.append(Paragraph('Employee Evaluation Report', title_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # Employee Photo and Info Section
    photo_info_data = []
    
    # Try to add photo
    photo_cell = ""
    if civil_servant.photo:
        try:
            # Get the photo path
            photo_path = civil_servant.photo.path
            if os.path.exists(photo_path):
                # Create image
                img = Image(photo_path, width=1.5*inch, height=1.5*inch)
                photo_cell = img
        except:
            photo_cell = Paragraph('<para align="center"><b>No Photo</b></para>', styles['Normal'])
    else:
        photo_cell = Paragraph('<para align="center"><b>No Photo</b></para>', styles['Normal'])
    
    # Employee info
    info_text = f'''
    <para>
    <b>Employee ID:</b> {civil_servant.employee_id}<br/>
    <b>Name:</b> {civil_servant.user.get_full_name()}<br/>
    <b>Department:</b> {civil_servant.department.name}<br/>
    <b>Designation:</b> {civil_servant.designation}<br/>
    <b>Joining Date:</b> {civil_servant.joining_date.strftime('%Y-%m-%d')}<br/>
    <b>Email:</b> {civil_servant.user.email}<br/>
    <b>Phone:</b> {civil_servant.phone}
    </para>
    '''
    info_cell = Paragraph(info_text, styles['Normal'])
    
    # Create table with photo and info
    photo_info_table = Table([[photo_cell, info_cell]], colWidths=[2*inch, 4.5*inch])
    photo_info_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (0, 0), 'CENTER'),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('BOX', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    
    elements.append(photo_info_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Evaluation Score
    elements.append(Paragraph('Evaluation Score', styles['Heading2']))
    score_data_table = [
        ['Metric', 'Score'],
        ['Final Score', f"{score_data['final_score']:.2f}/100"],
        ['Attendance Score', f"{score_data['attendance_score']:.2f}%"],
        ['Performance Score', f"{score_data['performance_score']:.2f}%"],
        ['Complaint Score', f"{score_data['complaint_score']:.2f}"],
    ]
    
    score_table = Table(score_data_table, colWidths=[3*inch, 3*inch])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ]))
    elements.append(score_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Attendance Summary
    elements.append(Paragraph('Attendance Summary (Last 30 Days)', styles['Heading2']))
    att_data = [['Total Days', 'Attendance %']]
    att_data.append([
        str(attendance_report['total_days']),
        f"{attendance_report['attendance_percentage']:.2f}%"
    ])
    
    att_table = Table(att_data, colWidths=[3*inch, 3*inch])
    att_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(att_table)
    
    # Footer
    elements.append(Spacer(1, 0.5*inch))
    footer_text = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    elements.append(Paragraph(footer_text, styles['Normal']))
    
    doc.build(elements)
    buffer.seek(0)
    
    response = HttpResponse(buffer.read(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=employee_report_{civil_servant.employee_id}_{datetime.now().strftime("%Y%m%d")}.pdf'
    return response
