from django import forms
from .models import LabTestType, LabOrder, LabReport


class LabTestTypeForm(forms.ModelForm):
    class Meta:
        model = LabTestType
        fields = ['name', 'description', 'price', 'normal_range', 'unit', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'normal_range': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 70-100 mg/dL'}),
            'unit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., mg/dL'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class LabOrderForm(forms.ModelForm):
    class Meta:
        model = LabOrder
        fields = ['patient', 'doctor', 'appointment', 'test_types', 'notes']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'appointment': forms.Select(attrs={'class': 'form-select'}),
            'test_types': forms.CheckboxSelectMultiple(),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['doctor'].required = False
        self.fields['doctor'].empty_label = "Select doctor (optional)"
        self.fields['appointment'].required = False
        self.fields['appointment'].empty_label = "Select appointment (optional)"
        self.fields['test_types'].queryset = LabTestType.objects.filter(is_active=True)


class LabReportForm(forms.ModelForm):
    class Meta:
        model = LabReport
        fields = ['lab_order', 'test_type', 'result_value', 'result_text', 'reference_range', 'unit', 'is_normal', 'file', 'notes']
        widgets = {
            'lab_order': forms.Select(attrs={'class': 'form-select'}),
            'test_type': forms.Select(attrs={'class': 'form-select'}),
            'result_value': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 85.5'}),
            'result_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'reference_range': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 70-100'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'is_normal': forms.Select(attrs={'class': 'form-select'}, choices=[(None, 'Select'), (True, 'Normal'), (False, 'Abnormal')]),
            'file': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['lab_order'].queryset = LabOrder.objects.exclude(status='cancelled')
        self.fields['reference_range'].required = False
        self.fields['unit'].required = False
        self.fields['file'].required = False
