from django import forms
from .models import Staff, Leave


class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = ['user_profile', 'department', 'designation', 'salary', 'joining_date', 'shift', 'is_active']
        widgets = {
            'user_profile': forms.Select(attrs={'class': 'form-select'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'designation': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Designation'}),
            'salary': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Salary', 'step': '0.01'}),
            'joining_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'shift': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class LeaveForm(forms.ModelForm):
    class Meta:
        model = Leave
        fields = ['staff', 'leave_type', 'start_date', 'end_date', 'reason']
        widgets = {
            'staff': forms.Select(attrs={'class': 'form-select'}),
            'leave_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Leave type'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Reason for leave'}),
        }
