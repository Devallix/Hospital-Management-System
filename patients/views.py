from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Patient
from .forms import PatientForm
from accounts.decorators import role_required


@login_required
def patient_list(request):
    query = request.GET.get('q', '')
    gender_filter = request.GET.get('gender', '')
    blood_filter = request.GET.get('blood_group', '')

    patients = Patient.objects.all()

    if query:
        patients = patients.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(phone__icontains=query) |
            Q(email__icontains=query)
        )
    if gender_filter:
        patients = patients.filter(gender=gender_filter)
    if blood_filter:
        patients = patients.filter(blood_group=blood_filter)

    context = {
        'patients': patients,
        'query': query,
        'gender_filter': gender_filter,
        'blood_filter': blood_filter,
        'gender_choices': Patient.GENDER_CHOICES,
        'blood_choices': Patient.BLOOD_GROUP_CHOICES,
    }
    return render(request, 'patients/patient_list.html', context)


@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    context = {
        'patient': patient,
    }
    return render(request, 'patients/patient_detail.html', context)


@login_required
@role_required('admin', 'receptionist', 'doctor')
def patient_create(request):
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save(commit=False)
            patient.created_by = request.user
            patient.save()
            messages.success(request, 'Patient registered successfully.')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm()
    context = {
        'form': form,
        'title': 'Register Patient',
    }
    return render(request, 'patients/patient_form.html', context)


@login_required
@role_required('admin', 'receptionist', 'doctor')
def patient_edit(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patient updated successfully.')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm(instance=patient)
    context = {
        'form': form,
        'patient': patient,
        'title': 'Edit Patient',
    }
    return render(request, 'patients/patient_form.html', context)


@login_required
@role_required('admin')
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        patient.delete()
        messages.success(request, 'Patient deleted successfully.')
        return redirect('patient_list')
    context = {
        'patient': patient,
    }
    return render(request, 'patients/patient_confirm_delete.html', context)
