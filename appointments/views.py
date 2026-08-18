from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from .models import Appointment
from .forms import AppointmentForm, AppointmentEditForm
from doctors.models import Doctor
from patients.models import Patient
from accounts.decorators import role_required


@login_required
def appointment_list(request):
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    doctor_filter = request.GET.get('doctor', '')
    date_filter = request.GET.get('date', '')

    appointments = Appointment.objects.select_related(
        'patient', 'doctor', 'doctor__user', 'created_by'
    ).all()

    if query:
        appointments = appointments.filter(
            Q(patient__first_name__icontains=query) |
            Q(patient__last_name__icontains=query) |
            Q(reason__icontains=query) |
            Q(notes__icontains=query)
        )
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    if doctor_filter:
        appointments = appointments.filter(doctor_id=doctor_filter)
    if date_filter:
        appointments = appointments.filter(appointment_date=date_filter)

    doctors = Doctor.objects.filter(is_active=True).select_related('user')

    today = timezone.now().date()
    total_appointments = Appointment.objects.count()
    today_appointments = Appointment.objects.filter(appointment_date=today).count()
    completed_appointments = Appointment.objects.filter(status='completed').count()
    scheduled_appointments = Appointment.objects.filter(status='scheduled').count()

    context = {
        'appointments': appointments,
        'query': query,
        'status_filter': status_filter,
        'doctor_filter': doctor_filter,
        'date_filter': date_filter,
        'doctors': doctors,
        'status_choices': Appointment.STATUS_CHOICES,
        'total_appointments': total_appointments,
        'today_appointments': today_appointments,
        'completed_appointments': completed_appointments,
        'scheduled_appointments': scheduled_appointments,
    }
    return render(request, 'appointments/appointment_list.html', context)


@login_required
def appointment_detail(request, pk):
    appointment = get_object_or_404(
        Appointment.objects.select_related('patient', 'doctor', 'doctor__user', 'created_by'),
        pk=pk
    )
    context = {
        'appointment': appointment,
    }
    return render(request, 'appointments/appointment_detail.html', context)


@login_required
@role_required('admin', 'receptionist', 'doctor')
def appointment_create(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.created_by = request.user
            appointment.save()
            messages.success(request, 'Appointment scheduled successfully.')
            return redirect('appointment_detail', pk=appointment.pk)
    else:
        initial_data = {}
        doctor_pk = request.GET.get('doctor')
        patient_pk = request.GET.get('patient')
        if doctor_pk:
            initial_data['doctor'] = doctor_pk
        if patient_pk:
            initial_data['patient'] = patient_pk
        form = AppointmentForm(initial=initial_data)
    context = {
        'form': form,
        'title': 'Schedule Appointment',
    }
    return render(request, 'appointments/appointment_form.html', context)


@login_required
@role_required('admin', 'receptionist', 'doctor')
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        form = AppointmentEditForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Appointment updated successfully.')
            return redirect('appointment_detail', pk=appointment.pk)
    else:
        form = AppointmentEditForm(instance=appointment)
    context = {
        'form': form,
        'appointment': appointment,
        'title': 'Edit Appointment',
    }
    return render(request, 'appointments/appointment_form.html', context)


@login_required
@role_required('admin', 'receptionist')
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'Appointment deleted successfully.')
        return redirect('appointment_list')
    context = {
        'appointment': appointment,
    }
    return render(request, 'appointments/appointment_confirm_delete.html', context)
