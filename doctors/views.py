from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Doctor
from .forms import DoctorForm, DoctorEditForm
from departments.models import Department
from accounts.decorators import role_required


@login_required
def doctor_list(request):
    query = request.GET.get('q', '')
    department_filter = request.GET.get('department', '')

    doctors = Doctor.objects.select_related('user', 'department').all()

    if query:
        doctors = doctors.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(specialization__icontains=query) |
            Q(qualification__icontains=query)
        )
    if department_filter:
        doctors = doctors.filter(department_id=department_filter)

    departments = Department.objects.filter(is_active=True)

    context = {
        'doctors': doctors,
        'query': query,
        'department_filter': department_filter,
        'departments': departments,
    }
    return render(request, 'doctors/doctor_list.html', context)


@login_required
def doctor_detail(request, pk):
    doctor = get_object_or_404(Doctor.objects.select_related('user', 'department'), pk=pk)
    appointments = doctor.appointments.all()[:10]
    context = {
        'doctor': doctor,
        'appointments': appointments,
    }
    return render(request, 'doctors/doctor_detail.html', context)


@login_required
@role_required('admin', 'receptionist')
def doctor_create(request):
    if request.method == 'POST':
        form = DoctorForm(request.POST)
        if form.is_valid():
            doctor = form.save()
            messages.success(request, 'Doctor profile created successfully.')
            return redirect('doctor_detail', pk=doctor.pk)
    else:
        form = DoctorForm()
    context = {
        'form': form,
        'title': 'Add Doctor',
    }
    return render(request, 'doctors/doctor_form.html', context)


@login_required
@role_required('admin', 'receptionist')
def doctor_edit(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        form = DoctorEditForm(request.POST, instance=doctor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Doctor profile updated successfully.')
            return redirect('doctor_detail', pk=doctor.pk)
    else:
        form = DoctorEditForm(instance=doctor)
    context = {
        'form': form,
        'doctor': doctor,
        'title': 'Edit Doctor',
    }
    return render(request, 'doctors/doctor_form.html', context)


@login_required
@role_required('admin')
def doctor_delete(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        doctor.delete()
        messages.success(request, 'Doctor deleted successfully.')
        return redirect('doctor_list')
    context = {
        'doctor': doctor,
    }
    return render(request, 'doctors/doctor_confirm_delete.html', context)
