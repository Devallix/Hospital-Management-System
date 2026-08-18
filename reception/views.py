from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import Admission, WalkIn
from .forms import AdmissionForm, WalkInForm


def check_reception_permission(user, require_write=False):
    if user.is_superuser:
        return True
    if hasattr(user, 'profile'):
        if require_write:
            return user.profile.role in ['admin', 'receptionist']
        return user.profile.role in ['admin', 'receptionist', 'doctor', 'nurse']
    return False


@login_required
def reception_desk(request):
    if not check_reception_permission(request.user):
        messages.error(request, 'You do not have permission to access reception.')
        return redirect('dashboard')

    active_admissions = Admission.objects.select_related(
        'patient', 'room', 'admitting_doctor'
    ).filter(status='admitted')

    waiting_walkins = WalkIn.objects.filter(status='waiting')
    in_progress_walkins = WalkIn.objects.filter(status='in_progress')

    today_admissions = Admission.objects.filter(
        admission_date__date=timezone.now().date()
    ).count()

    today_discharged = Admission.objects.filter(
        discharge_date__date=timezone.now().date()
    ).count()

    context = {
        'active_admissions': active_admissions,
        'waiting_walkins': waiting_walkins,
        'in_progress_walkins': in_progress_walkins,
        'total_active_admissions': active_admissions.count(),
        'total_waiting_walkins': waiting_walkins.count(),
        'today_admissions': today_admissions,
        'today_discharged': today_discharged,
    }
    return render(request, 'reception/reception_desk.html', context)


@login_required
def admission_list(request):
    if not check_reception_permission(request.user):
        messages.error(request, 'You do not have permission to view admissions.')
        return redirect('dashboard')

    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')

    admissions = Admission.objects.select_related('patient', 'room', 'admitting_doctor').all()

    if status_filter:
        admissions = admissions.filter(status=status_filter)
    if search:
        admissions = admissions.filter(
            Q(patient__first_name__icontains=search) |
            Q(patient__last_name__icontains=search) |
            Q(reason__icontains=search)
        )

    context = {
        'admissions': admissions,
        'status_filter': status_filter,
        'search': search,
        'total_admissions': Admission.objects.count(),
        'active_admissions': Admission.objects.filter(status='admitted').count(),
        'discharged_count': Admission.objects.filter(status='discharged').count(),
    }
    return render(request, 'reception/admission_list.html', context)


@login_required
def admission_create(request):
    if not check_reception_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to create admissions.')
        return redirect('admission_list')

    if request.method == 'POST':
        form = AdmissionForm(request.POST)
        if form.is_valid():
            admission = form.save(commit=False)
            admission.created_by = request.user
            admission.save()
            messages.success(request, f'Admission #{admission.pk} created successfully.')
            return redirect('admission_detail', pk=admission.pk)
    else:
        form = AdmissionForm()

    context = {
        'form': form,
        'title': 'New Admission',
    }
    return render(request, 'reception/admission_form.html', context)


@login_required
def admission_detail(request, pk):
    if not check_reception_permission(request.user):
        messages.error(request, 'You do not have permission to view admission details.')
        return redirect('admission_list')

    admission = get_object_or_404(
        Admission.objects.select_related('patient', 'room', 'admitting_doctor', 'created_by'),
        pk=pk
    )

    context = {
        'admission': admission,
    }
    return render(request, 'reception/admission_detail.html', context)


@login_required
def admission_discharge(request, pk):
    if not check_reception_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to discharge patients.')
        return redirect('admission_list')

    admission = get_object_or_404(Admission, pk=pk)

    if admission.status != 'admitted':
        messages.warning(request, 'This patient is not currently admitted.')
        return redirect('admission_detail', pk=pk)

    if request.method == 'POST':
        admission.status = 'discharged'
        admission.discharge_date = timezone.now()
        discharge_notes = request.POST.get('discharge_notes', '')
        if discharge_notes:
            admission.notes = f"{admission.notes}\n\nDischarge Notes: {discharge_notes}" if admission.notes else f"Discharge Notes: {discharge_notes}"
        admission.save()
        messages.success(request, f'Patient {admission.patient} discharged successfully.')
        return redirect('admission_detail', pk=pk)

    context = {
        'admission': admission,
    }
    return render(request, 'reception/admission_detail.html', context)


@login_required
def walkin_list(request):
    if not check_reception_permission(request.user):
        messages.error(request, 'You do not have permission to view walk-ins.')
        return redirect('dashboard')

    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')

    walkins = WalkIn.objects.select_related('assigned_to').all()

    if status_filter:
        walkins = walkins.filter(status=status_filter)
    if search:
        walkins = walkins.filter(
            Q(name__icontains=search) |
            Q(purpose__icontains=search) |
            Q(phone__icontains=search)
        )

    context = {
        'walkins': walkins,
        'status_filter': status_filter,
        'search': search,
        'total_walkins': WalkIn.objects.count(),
        'waiting_count': WalkIn.objects.filter(status='waiting').count(),
        'in_progress_count': WalkIn.objects.filter(status='in_progress').count(),
    }
    return render(request, 'reception/walkin_list.html', context)


@login_required
def walkin_create(request):
    if not check_reception_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to create walk-in records.')
        return redirect('walkin_list')

    if request.method == 'POST':
        form = WalkInForm(request.POST)
        if form.is_valid():
            walkin = form.save()
            messages.success(request, f'Walk-in "{walkin.name}" registered successfully.')
            return redirect('walkin_list')
    else:
        form = WalkInForm()

    context = {
        'form': form,
        'title': 'Register Walk-In',
    }
    return render(request, 'reception/walkin_form.html', context)


@login_required
def walkin_edit(request, pk):
    if not check_reception_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to edit walk-in records.')
        return redirect('walkin_list')

    walkin = get_object_or_404(WalkIn, pk=pk)

    if request.method == 'POST':
        form = WalkInForm(request.POST, instance=walkin)
        if form.is_valid():
            form.save()
            messages.success(request, f'Walk-in "{walkin.name}" updated successfully.')
            return redirect('walkin_list')
    else:
        form = WalkInForm(instance=walkin)

    context = {
        'form': form,
        'walkin': walkin,
        'title': f'Edit Walk-In: {walkin.name}',
    }
    return render(request, 'reception/walkin_form.html', context)
