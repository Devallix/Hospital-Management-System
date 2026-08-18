from django import forms
from .models import Floor, Room, Bed


class FloorForm(forms.ModelForm):
    class Meta:
        model = Floor
        fields = ['number', 'name', 'department']
        widgets = {
            'number': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Floor number'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Floor name'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
        }


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['room_number', 'floor', 'room_type', 'bed_capacity', 'status', 'daily_rate', 'department']
        widgets = {
            'room_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Room number'}),
            'floor': forms.Select(attrs={'class': 'form-select'}),
            'room_type': forms.Select(attrs={'class': 'form-select'}),
            'bed_capacity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Bed capacity'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'daily_rate': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Daily rate', 'step': '0.01'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
        }


class BedForm(forms.ModelForm):
    class Meta:
        model = Bed
        fields = ['room', 'bed_number', 'status', 'patient']
        widgets = {
            'room': forms.Select(attrs={'class': 'form-select'}),
            'bed_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Bed number'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'patient': forms.Select(attrs={'class': 'form-select'}),
        }
