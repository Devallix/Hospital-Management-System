from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Staff, Leave
from .forms import StaffForm, LeaveForm
from accounts.decorators import admin_required


@login_required
@admin_required
def staff_list(request):
    query = request.GET.get('q', '')
    dept_filter = request.GET.get('department', '')
    shift_filter = request.GET.get('shift', '')

    staff = Staff.objects.select_related('user_profile', 'user_profile__user', 'department').all()

    if query:
        staff = staff.filter(
            Q(user_profile__user__first_name__icontains=query) |
            Q(user_profile__user__last_name__icontains=query) |
            Q(designation__icontains=query)
        )
    if dept_filter:
        staff = staff.filter(department__id=dept_filter)
    if shift_filter:
        staff = staff.filter(shift=shift_filter)

    from departments.models import Department
    departments = Department.objects.all()

    context = {
        'staff_list': staff,
        'departments': departments,
        'query': query,
        'dept_filter': dept_filter,
        'shift_filter': shift_filter,
        'total_staff': Staff.objects.count(),
        'active_staff': Staff.objects.filter(is_active=True).count(),
        'shift_choices': Staff.SHIFT_CHOICES,
    }
    return render(request, 'staff/staff_list.html', context)


@login_required
@admin_required
def staff_create(request):
    if request.method == 'POST':
        form = StaffForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Staff member added successfully.')
            return redirect('staff_list')
    else:
        form = StaffForm()
    context = {
        'form': form,
        'title': 'Add Staff Member',
    }
    return render(request, 'staff/staff_form.html', context)


@login_required
@admin_required
def staff_detail(request, pk):
    staff = get_object_or_404(Staff.objects.select_related('user_profile', 'user_profile__user', 'department'), pk=pk)
    leaves = staff.leaves.all()[:10]
    pending_leaves = staff.leaves.filter(status='pending').count()
    approved_leaves = staff.leaves.filter(status='approved').count()
    context = {
        'staff_member': staff,
        'leaves': leaves,
        'pending_leaves': pending_leaves,
        'approved_leaves': approved_leaves,
    }
    return render(request, 'staff/staff_detail.html', context)


@login_required
@admin_required
def staff_edit(request, pk):
    staff = get_object_or_404(Staff, pk=pk)
    if request.method == 'POST':
        form = StaffForm(request.POST, instance=staff)
        if form.is_valid():
            form.save()
            messages.success(request, 'Staff member updated successfully.')
            return redirect('staff_list')
    else:
        form = StaffForm(instance=staff)
    context = {
        'form': form,
        'staff_member': staff,
        'title': f'Edit {staff.user_profile.full_name}',
    }
    return render(request, 'staff/staff_form.html', context)


@login_required
def leave_list(request):
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')

    leaves = Leave.objects.select_related('staff', 'staff__user_profile', 'staff__user_profile__user', 'approved_by').all()

    if not request.user.is_staff or request.user.profile.role != 'admin':
        leaves = leaves.filter(staff__user_profile__user=request.user)

    if query:
        leaves = leaves.filter(
            Q(staff__user_profile__user__first_name__icontains=query) |
            Q(staff__user_profile__user__last_name__icontains=query) |
            Q(leave_type__icontains=query)
        )
    if status_filter:
        leaves = leaves.filter(status=status_filter)

    context = {
        'leaves': leaves,
        'query': query,
        'status_filter': status_filter,
        'total_leaves': leaves.count(),
        'pending_leaves': leaves.filter(status='pending').count(),
        'approved_leaves': leaves.filter(status='approved').count(),
        'status_choices': Leave.STATUS_CHOICES,
    }
    return render(request, 'staff/leave_list.html', context)


@login_required
def leave_create(request):
    if request.method == 'POST':
        form = LeaveForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            if not request.user.is_staff or request.user.profile.role != 'admin':
                try:
                    leave.staff = request.user.profile.staff_record
                except Staff.DoesNotExist:
                    messages.error(request, 'No staff record found for your account.')
                    return redirect('leave_list')
            leave.save()
            messages.success(request, 'Leave request submitted successfully.')
            return redirect('leave_list')
    else:
        form = LeaveForm()
        if not request.user.is_staff or request.user.profile.role != 'admin':
            try:
                staff_record = request.user.profile.staff_record
                form.fields['staff'].initial = staff_record
                form.fields['staff'].widget = forms.HiddenInput()
            except Staff.DoesNotExist:
                messages.error(request, 'No staff record found for your account.')
                return redirect('leave_list')
    context = {
        'form': form,
        'title': 'Request Leave',
    }
    return render(request, 'staff/leave_form.html', context)


@login_required
@admin_required
def leave_approve(request, pk):
    leave = get_object_or_404(Leave, pk=pk)
    if request.method == 'POST':
        leave.status = 'approved'
        leave.approved_by = request.user
        leave.save()
        messages.success(request, f'Leave for {leave.staff} has been approved.')
    return redirect('leave_list')


@login_required
@admin_required
def leave_reject(request, pk):
    leave = get_object_or_404(Leave, pk=pk)
    if request.method == 'POST':
        leave.status = 'rejected'
        leave.approved_by = request.user
        leave.save()
        messages.success(request, f'Leave for {leave.staff} has been rejected.')
    return redirect('leave_list')
