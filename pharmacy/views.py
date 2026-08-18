from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from .models import Medicine, MedicineCategory, MedicineSale, Prescription, PrescriptionItem
from .forms import MedicineForm, MedicineSaleForm, PrescriptionForm, PrescriptionItemForm
from datetime import date


def check_pharmacy_permission(user, require_write=False):
    if user.is_superuser or hasattr(user, 'profile') and user.profile.role in ['admin', 'pharmacist']:
        return True
    return False


@login_required
def medicine_list(request):
    if not check_pharmacy_permission(request.user):
        messages.error(request, 'You do not have permission to access pharmacy.')
        return redirect('dashboard')
    
    category_filter = request.GET.get('category', '')
    search = request.GET.get('search', '')
    stock_filter = request.GET.get('stock', '')
    
    medicines = Medicine.objects.select_related('category').all()
    
    if category_filter:
        medicines = medicines.filter(category_id=category_filter)
    if search:
        medicines = medicines.filter(Q(name__icontains=search) | Q(generic_name__icontains=search) | Q(batch_number__icontains=search))
    if stock_filter == 'low':
        medicines = [m for m in medicines if m.is_low_stock]
    elif stock_filter == 'out':
        medicines = medicines.filter(quantity_in_stock=0)
    elif stock_filter == 'expired':
        medicines = [m for m in medicines if m.is_expired]
    
    categories = MedicineCategory.objects.all()
    
    context = {
        'medicines': medicines,
        'categories': categories,
        'category_filter': category_filter,
        'search': search,
        'stock_filter': stock_filter,
        'total_medicines': Medicine.objects.count(),
        'low_stock_count': sum(1 for m in Medicine.objects.all() if m.is_low_stock),
        'expired_count': sum(1 for m in Medicine.objects.all() if m.is_expired),
        'total_stock_value': Medicine.objects.aggregate(total=Sum('price'))['total'] or 0,
    }
    return render(request, 'pharmacy/medicine_list.html', context)


@login_required
def medicine_create(request):
    if not check_pharmacy_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to add medicines.')
        return redirect('medicine_list')
    
    if request.method == 'POST':
        form = MedicineForm(request.POST)
        if form.is_valid():
            medicine = form.save()
            messages.success(request, f'Medicine {medicine.name} added successfully.')
            return redirect('medicine_detail', pk=medicine.pk)
    else:
        form = MedicineForm()
    
    context = {
        'form': form,
        'title': 'Add New Medicine',
    }
    return render(request, 'pharmacy/medicine_form.html', context)


@login_required
def medicine_detail(request, pk):
    if not check_pharmacy_permission(request.user):
        messages.error(request, 'You do not have permission to view medicines.')
        return redirect('medicine_list')
    
    medicine = get_object_or_404(Medicine, pk=pk)
    sales = medicine.sales.all().order_by('-sold_at')[:10]
    
    context = {
        'medicine': medicine,
        'sales': sales,
    }
    return render(request, 'pharmacy/medicine_detail.html', context)


@login_required
def medicine_edit(request, pk):
    if not check_pharmacy_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to edit medicines.')
        return redirect('medicine_list')
    
    medicine = get_object_or_404(Medicine, pk=pk)
    
    if request.method == 'POST':
        form = MedicineForm(request.POST, instance=medicine)
        if form.is_valid():
            form.save()
            messages.success(request, f'Medicine {medicine.name} updated successfully.')
            return redirect('medicine_detail', pk=pk)
    else:
        form = MedicineForm(instance=medicine)
    
    context = {
        'form': form,
        'medicine': medicine,
        'title': f'Edit {medicine.name}',
    }
    return render(request, 'pharmacy/medicine_form.html', context)


@login_required
def medicine_delete(request, pk):
    if not check_pharmacy_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to delete medicines.')
        return redirect('medicine_list')
    
    medicine = get_object_or_404(Medicine, pk=pk)
    
    if request.method == 'POST':
        name = medicine.name
        medicine.delete()
        messages.success(request, f'Medicine {name} deleted successfully.')
        return redirect('medicine_list')
    
    context = {
        'medicine': medicine,
    }
    return render(request, 'pharmacy/medicine_confirm_delete.html', context)


@login_required
def medicine_sell(request, pk):
    if not check_pharmacy_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to sell medicines.')
        return redirect('medicine_list')
    
    medicine = get_object_or_404(Medicine, pk=pk)
    
    if medicine.quantity_in_stock <= 0:
        messages.error(request, f'{medicine.name} is out of stock.')
        return redirect('medicine_detail', pk=pk)
    
    if request.method == 'POST':
        form = MedicineSaleForm(request.POST)
        if form.is_valid():
            sale = form.save(commit=False)
            sale.unit_price = medicine.price
            sale.sold_by = request.user
            
            if sale.quantity > medicine.quantity_in_stock:
                messages.error(request, f'Insufficient stock. Available: {medicine.quantity_in_stock}')
                return redirect('medicine_sell', pk=pk)
            
            medicine.quantity_in_stock -= sale.quantity
            medicine.save()
            sale.save()
            
            messages.success(request, f'Sale recorded: {sale.quantity} x {medicine.name}')
            return redirect('medicine_detail', pk=pk)
    else:
        form = MedicineSaleForm(initial={'medicine': medicine, 'unit_price': medicine.price})
    
    context = {
        'form': form,
        'medicine': medicine,
    }
    return render(request, 'pharmacy/sell_form.html', context)


@login_required
def medicine_sales(request):
    if not check_pharmacy_permission(request.user):
        messages.error(request, 'You do not have permission to view sales.')
        return redirect('dashboard')
    
    sales = MedicineSale.objects.select_related('medicine', 'patient', 'sold_by').all()
    
    total_sales = sales.aggregate(total=Sum('total_price'))['total'] or 0
    
    context = {
        'sales': sales,
        'total_sales': total_sales,
    }
    return render(request, 'pharmacy/sales_list.html', context)


@login_required
def low_stock(request):
    if not check_pharmacy_permission(request.user):
        messages.error(request, 'You do not have permission to view stock alerts.')
        return redirect('dashboard')
    
    low_stock_medicines = [m for m in Medicine.objects.filter(is_active=True) if m.is_low_stock]
    expired_medicines = [m for m in Medicine.objects.filter(is_active=True) if m.is_expired]
    
    context = {
        'low_stock_medicines': low_stock_medicines,
        'expired_medicines': expired_medicines,
    }
    return render(request, 'pharmacy/low_stock.html', context)


@login_required
def prescription_list(request):
    if not check_pharmacy_permission(request.user):
        messages.error(request, 'You do not have permission to view prescriptions.')
        return redirect('dashboard')
    
    prescriptions = Prescription.objects.select_related('patient', 'doctor').all()
    
    context = {
        'prescriptions': prescriptions,
    }
    return render(request, 'pharmacy/prescription_list.html', context)
