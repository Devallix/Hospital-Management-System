from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Department
from .forms import DepartmentForm
from accounts.decorators import role_required


@login_required
def department_list(request):
    query = request.GET.get('q', '')
    departments = Department.objects.all()
    if query:
        departments = departments.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    context = {
        'departments': departments,
        'query': query,
    }
    return render(request, 'departments/department_list.html', context)


@login_required
@role_required('admin')
def department_create(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department created successfully.')
            return redirect('department_list')
    else:
        form = DepartmentForm()
    context = {
        'form': form,
        'title': 'Create Department',
    }
    return render(request, 'departments/department_form.html', context)


@login_required
@role_required('admin')
def department_edit(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated successfully.')
            return redirect('department_list')
    else:
        form = DepartmentForm(instance=department)
    context = {
        'form': form,
        'department': department,
        'title': 'Edit Department',
    }
    return render(request, 'departments/department_form.html', context)


@login_required
@role_required('admin')
def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        department.delete()
        messages.success(request, 'Department deleted successfully.')
        return redirect('department_list')
    context = {
        'department': department,
    }
    return render(request, 'departments/department_confirm_delete.html', context)
