from django import forms
from django.contrib.auth.models import User
from .models import (
    CivilServant, Attendance, Performance, Complaint, Department, 
    LeaveApplication, Promotion, SalaryStructure
)

class CivilServantForm(forms.ModelForm):
    # User fields
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput(), required=False, 
                               help_text="Leave blank to keep current password")
    
    class Meta:
        model = CivilServant
        fields = ['employee_id', 'department', 'designation', 'joining_date', 
                  'phone', 'address', 'photo', 'is_active']
        widgets = {
            'joining_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'employee_id': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'designation': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            # Editing existing employee
            self.fields['username'].initial = self.instance.user.username
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email
            self.fields['password'].required = False
        else:
            self.fields['password'].required = True

class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['civil_servant', 'date', 'status', 'remarks']
        widgets = {
            'civil_servant': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class PerformanceForm(forms.ModelForm):
    class Meta:
        model = Performance
        fields = ['civil_servant', 'evaluation_period_start', 'evaluation_period_end', 
                  'rating', 'comments']
        widgets = {
            'civil_servant': forms.Select(attrs={'class': 'form-select'}),
            'evaluation_period_start': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'evaluation_period_end': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 10, 'step': 0.1}),
            'comments': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['civil_servant', 'complaint_id', 'complainant_name', 
                  'complainant_contact', 'description', 'status', 'resolution']
        widgets = {
            'civil_servant': forms.Select(attrs={'class': 'form-select'}),
            'complaint_id': forms.TextInput(attrs={'class': 'form-control'}),
            'complainant_name': forms.TextInput(attrs={'class': 'form-control'}),
            'complainant_contact': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'resolution': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'code', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class PromotionForm(forms.ModelForm):
    class Meta:
        model = Promotion
        fields = ['civil_servant', 'current_designation', 'proposed_designation', 
                  'eligibility_score', 'is_eligible', 'promotion_date', 'remarks']
        widgets = {
            'civil_servant': forms.Select(attrs={'class': 'form-select'}),
            'current_designation': forms.TextInput(attrs={'class': 'form-control'}),
            'proposed_designation': forms.TextInput(attrs={'class': 'form-control'}),
            'eligibility_score': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'is_eligible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'promotion_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class LeaveApplicationForm(forms.ModelForm):
    class Meta:
        model = LeaveApplication
        fields = ['leave_type', 'start_date', 'end_date', 'reason']
        widgets = {
            'leave_type': forms.Select(attrs={'class': 'form-select'}),
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        
        if start_date and end_date:
            if end_date < start_date:
                raise forms.ValidationError('End date must be after or equal to start date')
        
        return cleaned_data


class SalaryStructureForm(forms.ModelForm):
    class Meta:
        model = SalaryStructure
        fields = ['designation', 'basic_salary', 'hra', 'da', 'ta', 'medical_allowance',
                  'other_allowances', 'pf_percentage', 'tax_percentage', 
                  'performance_bonus_enabled', 'bonus_percentage', 'per_day_deduction']
        widgets = {
            'designation': forms.TextInput(attrs={'class': 'form-control'}),
            'basic_salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'hra': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'da': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'ta': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'medical_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'other_allowances': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'pf_percentage': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'tax_percentage': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'performance_bonus_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'bonus_percentage': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'per_day_deduction': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }
