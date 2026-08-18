from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import LabTestType, LabOrder, LabReport
from .forms import LabTestTypeForm, LabOrderForm, LabReportForm


def check_lab_permission(user, require_write=False):
    if user.is_superuser:
        return True
    if hasattr(user, 'profile'):
        if require_write:
            return user.profile.role in ['admin', 'doctor']
        return user.profile.role in ['admin', 'doctor', 'pharmacist', 'nurse', 'lab technician']
    return False


@login_required
def lab_test_list(request):
    if not check_lab_permission(request.user):
        messages.error(request, 'You do not have permission to access laboratory.')
        return redirect('dashboard')

    search = request.GET.get('search', '')
    tests = LabTestType.objects.all()

    if search:
        tests = tests.filter(Q(name__icontains=search) | Q(description__icontains=search))

    context = {
        'tests': tests,
        'search': search,
        'total_tests': LabTestType.objects.count(),
        'active_tests': LabTestType.objects.filter(is_active=True).count(),
    }
    return render(request, 'laboratory/lab_test_list.html', context)


@login_required
def lab_test_create(request):
    if not check_lab_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to create test types.')
        return redirect('lab_test_list')

    if request.method == 'POST':
        form = LabTestTypeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Lab test type created successfully.')
            return redirect('lab_test_list')
    else:
        form = LabTestTypeForm()

    context = {
        'form': form,
        'title': 'Add Lab Test Type',
    }
    return render(request, 'laboratory/lab_test_form.html', context)


@login_required
def lab_test_edit(request, pk):
    if not check_lab_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to edit test types.')
        return redirect('lab_test_list')

    test_type = get_object_or_404(LabTestType, pk=pk)

    if request.method == 'POST':
        form = LabTestTypeForm(request.POST, instance=test_type)
        if form.is_valid():
            form.save()
            messages.success(request, f'Test type "{test_type.name}" updated successfully.')
            return redirect('lab_test_list')
    else:
        form = LabTestTypeForm(instance=test_type)

    context = {
        'form': form,
        'test_type': test_type,
        'title': f'Edit {test_type.name}',
    }
    return render(request, 'laboratory/lab_test_form.html', context)


@login_required
def lab_order_list(request):
    if not check_lab_permission(request.user):
        messages.error(request, 'You do not have permission to access laboratory orders.')
        return redirect('dashboard')

    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')

    orders = LabOrder.objects.select_related('patient', 'doctor').prefetch_related('test_types').all()

    if status_filter:
        orders = orders.filter(status=status_filter)
    if search:
        orders = orders.filter(
            Q(patient__first_name__icontains=search) |
            Q(patient__last_name__icontains=search) |
            Q(notes__icontains=search)
        )

    context = {
        'orders': orders,
        'status_filter': status_filter,
        'search': search,
        'total_orders': LabOrder.objects.count(),
        'pending_orders': LabOrder.objects.filter(status='pending').count(),
        'in_progress_orders': LabOrder.objects.filter(status='in_progress').count(),
        'completed_orders': LabOrder.objects.filter(status='completed').count(),
    }
    return render(request, 'laboratory/lab_order_list.html', context)


@login_required
def lab_order_create(request):
    if not check_lab_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to create lab orders.')
        return redirect('lab_order_list')

    if request.method == 'POST':
        form = LabOrderForm(request.POST)
        if form.is_valid():
            order = form.save()
            messages.success(request, f'Lab order #{order.pk} created successfully.')
            return redirect('lab_order_detail', pk=order.pk)
    else:
        form = LabOrderForm()

    context = {
        'form': form,
        'title': 'New Lab Order',
    }
    return render(request, 'laboratory/lab_order_form.html', context)


@login_required
def lab_order_detail(request, pk):
    if not check_lab_permission(request.user):
        messages.error(request, 'You do not have permission to view lab orders.')
        return redirect('lab_order_list')

    order = get_object_or_404(
        LabOrder.objects.select_related('patient', 'doctor', 'appointment').prefetch_related('test_types'),
        pk=pk
    )
    reports = order.reports.select_related('test_type', 'verified_by').all()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_status':
            new_status = request.POST.get('new_status')
            if new_status in dict(LabOrder.STATUS_CHOICES):
                order.status = new_status
                if new_status == 'completed':
                    order.completed_at = timezone.now()
                order.save()
                messages.success(request, f'Order status updated to {order.get_status_display()}.')
                return redirect('lab_order_detail', pk=pk)

    context = {
        'order': order,
        'reports': reports,
    }
    return render(request, 'laboratory/lab_order_detail.html', context)


@login_required
def lab_report_create(request, order_pk=None):
    if not check_lab_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to create lab reports.')
        return redirect('lab_order_list')

    initial = {}
    if order_pk:
        order = get_object_or_404(LabOrder, pk=order_pk)
        initial['lab_order'] = order

    if request.method == 'POST':
        form = LabReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save()
            messages.success(request, f'Report for {report.test_type.name} created successfully.')
            return redirect('lab_order_detail', pk=report.lab_order.pk)
    else:
        form = LabReportForm(initial=initial)

    context = {
        'form': form,
        'title': 'Add Lab Report',
    }
    return render(request, 'laboratory/lab_report_form.html', context)


@login_required
def lab_reports(request):
    if not check_lab_permission(request.user):
        messages.error(request, 'You do not have permission to view lab reports.')
        return redirect('dashboard')

    search = request.GET.get('search', '')
    verified_filter = request.GET.get('verified', '')

    reports = LabReport.objects.select_related('lab_order', 'test_type', 'verified_by').all()

    if search:
        reports = reports.filter(
            Q(lab_order__patient__first_name__icontains=search) |
            Q(lab_order__patient__last_name__icontains=search) |
            Q(test_type__name__icontains=search)
        )
    if verified_filter == 'verified':
        reports = reports.filter(verified_by__isnull=False)
    elif verified_filter == 'pending':
        reports = reports.filter(verified_by__isnull=True)

    context = {
        'reports': reports,
        'search': search,
        'verified_filter': verified_filter,
    }
    return render(request, 'laboratory/lab_reports.html', context)


@login_required
def lab_report_verify(request, pk):
    if not check_lab_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to verify reports.')
        return redirect('lab_order_list')

    report = get_object_or_404(LabReport, pk=pk)

    if request.method == 'POST':
        report.verified_by = request.user
        report.verified_at = timezone.now()
        report.save()
        messages.success(request, f'Report for {report.test_type.name} verified successfully.')

    return redirect('lab_order_detail', pk=report.lab_order.pk)
