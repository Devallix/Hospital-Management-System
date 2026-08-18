from django import forms
from django.contrib.auth.models import User
from .models import Doctor
from departments.models import Department


class DoctorForm(forms.ModelForm):
    user = forms.ModelChoiceField(
        queryset=User.objects.filter(doctor_profile__isnull=True),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='User Account',
        help_text='Select a user that is not already linked to a doctor profile.',
    )

    class Meta:
        model = Doctor
        fields = [
            'user', 'department', 'specialization', 'qualification',
            'experience_years', 'consultation_fee', 'license_number',
            'available_days', 'available_from', 'available_to',
            'bio', 'is_active',
        ]
        widgets = {
            'department': forms.Select(attrs={'class': 'form-select'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Cardiology, Neurology'}),
            'qualification': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. MBBS, MD, PhD'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'consultation_fee': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'license_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Medical license number'}),
            'available_days': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mon,Tue,Wed,Thu,Fri'}),
            'available_from': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'available_to': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief biography or notes about the doctor'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        instance = kwargs.get('instance')
        super().__init__(*args, **kwargs)
        if instance and instance.pk:
            self.fields['user'].queryset = User.objects.filter(
                models.Q(doctor_profile__isnull=True) | models.Q(pk=instance.user.pk)
            )
            self.fields['user'].initial = instance.user
            self.fields['user'].widget.attrs['disabled'] = True
        else:
            self.fields['user'].queryset = User.objects.filter(doctor_profile__isnull=True)

    def clean_user(self):
        if self.instance and self.instance.pk:
            return self.instance.user
        return self.cleaned_data.get('user')


class DoctorEditForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = [
            'department', 'specialization', 'qualification',
            'experience_years', 'consultation_fee', 'license_number',
            'available_days', 'available_from', 'available_to',
            'bio', 'is_active',
        ]
        widgets = {
            'department': forms.Select(attrs={'class': 'form-select'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Cardiology, Neurology'}),
            'qualification': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. MBBS, MD, PhD'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'consultation_fee': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'license_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Medical license number'}),
            'available_days': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mon,Tue,Wed,Thu,Fri'}),
            'available_from': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'available_to': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief biography or notes about the doctor'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
