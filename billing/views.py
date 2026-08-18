from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.template.loader import render_to_string
from .models import Bill, BillItem, Payment
from .forms import BillForm, BillItemForm, PaymentForm


def check_billing_permission(user, require_write=False):
    if user.is_superuser or hasattr(user, 'profile') and user.profile.role in ['admin', 'accountant']:
        return True
    if not require_write and hasattr(user, 'profile') and user.profile.role in ['doctor', 'nurse', 'receptionist']:
        return True
    if not require_write and hasattr(user, 'profile') and user.profile.role in ['pharmacist']:
        return True
    return False


@login_required
def bill_list(request):
    if not check_billing_permission(request.user):
        messages.error(request, 'You do not have permission to access billing.')
        return redirect('dashboard')
    
    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')
    
    bills = Bill.objects.select_related('patient', 'created_by').all()
    
    if status_filter:
        bills = bills.filter(status=status_filter)
    if search:
        bills = bills.filter(bill_number__icontains=search) | bills.filter(patient__first_name__icontains=search) | bills.filter(patient__last_name__icontains=search)
    
    context = {
        'bills': bills,
        'status_filter': status_filter,
        'search': search,
        'total_bills': bills.count(),
        'unpaid_bills': Bill.objects.filter(status='unpaid').count(),
        'paid_bills': Bill.objects.filter(status='paid').count(),
        'total_revenue': sum(b.paid_amount for b in Bill.objects.filter(status='paid')),
    }
    return render(request, 'billing/bill_list.html', context)


@login_required
def bill_create(request):
    if not check_billing_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to create bills.')
        return redirect('bill_list')
    
    if request.method == 'POST':
        form = BillForm(request.POST)
        if form.is_valid():
            bill = form.save(commit=False)
            bill.created_by = request.user
            bill.save()
            
            # Handle bill items
            descriptions = request.POST.getlist('item_description[]')
            quantities = request.POST.getlist('item_quantity[]')
            unit_prices = request.POST.getlist('item_unit_price[]')
            
            total = 0
            for i in range(len(descriptions)):
                if descriptions[i] and quantities[i] and unit_prices[i]:
                    qty = int(quantities[i])
                    price = float(unit_prices[i])
                    BillItem.objects.create(
                        bill=bill,
                        description=descriptions[i],
                        quantity=qty,
                        unit_price=price,
                        total=qty * price
                    )
                    total += qty * price
            
            bill.total_amount = total
            bill.save()
            
            messages.success(request, f'Bill {bill.bill_number} created successfully.')
            return redirect('bill_detail', pk=bill.pk)
    else:
        form = BillForm()
    
    context = {
        'form': form,
        'title': 'Create New Bill',
    }
    return render(request, 'billing/bill_form.html', context)


@login_required
def bill_detail(request, pk):
    if not check_billing_permission(request.user):
        messages.error(request, 'You do not have permission to view bills.')
        return redirect('bill_list')
    
    bill = get_object_or_404(Bill, pk=pk)
    items = bill.items.all()
    payments = bill.payments.all().order_by('-payment_date')
    
    context = {
        'bill': bill,
        'items': items,
        'payments': payments,
    }
    return render(request, 'billing/bill_detail.html', context)


@login_required
def bill_edit(request, pk):
    if not check_billing_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to edit bills.')
        return redirect('bill_list')
    
    bill = get_object_or_404(Bill, pk=pk)
    
    if bill.status == 'paid':
        messages.warning(request, 'Cannot edit a fully paid bill.')
        return redirect('bill_detail', pk=pk)
    
    if request.method == 'POST':
        form = BillForm(request.POST, instance=bill)
        if form.is_valid():
            bill = form.save()
            
            # Delete existing items and recreate
            bill.items.all().delete()
            
            descriptions = request.POST.getlist('item_description[]')
            quantities = request.POST.getlist('item_quantity[]')
            unit_prices = request.POST.getlist('item_unit_price[]')
            
            total = 0
            for i in range(len(descriptions)):
                if descriptions[i] and quantities[i] and unit_prices[i]:
                    qty = int(quantities[i])
                    price = float(unit_prices[i])
                    BillItem.objects.create(
                        bill=bill,
                        description=descriptions[i],
                        quantity=qty,
                        unit_price=price,
                        total=qty * price
                    )
                    total += qty * price
            
            bill.total_amount = total
            bill.save()
            
            messages.success(request, f'Bill {bill.bill_number} updated successfully.')
            return redirect('bill_detail', pk=pk)
    else:
        form = BillForm(instance=bill)
    
    items = bill.items.all()
    
    context = {
        'form': form,
        'bill': bill,
        'items': items,
        'title': f'Edit Bill {bill.bill_number}',
    }
    return render(request, 'billing/bill_form.html', context)


@login_required
def bill_delete(request, pk):
    if not check_billing_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to delete bills.')
        return redirect('bill_list')
    
    bill = get_object_or_404(Bill, pk=pk)
    
    if request.method == 'POST':
        bill_number = bill.bill_number
        bill.delete()
        messages.success(request, f'Bill {bill_number} deleted successfully.')
        return redirect('bill_list')
    
    context = {
        'bill': bill,
    }
    return render(request, 'billing/bill_confirm_delete.html', context)


@login_required
def bill_payment(request, pk):
    if not check_billing_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to process payments.')
        return redirect('bill_list')
    
    bill = get_object_or_404(Bill, pk=pk)
    
    if bill.status == 'paid':
        messages.warning(request, 'This bill is already fully paid.')
        return redirect('bill_detail', pk=pk)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.bill = bill
            payment.received_by = request.user
            payment.save()
            messages.success(request, f'Payment of {payment.amount} recorded successfully.')
            return redirect('bill_detail', pk=pk)
    else:
        form = PaymentForm(initial={'payment_method': bill.payment_method})
    
    context = {
        'form': form,
        'bill': bill,
    }
    return render(request, 'billing/payment_form.html', context)


@login_required
def bill_invoice(request, pk):
    if not check_billing_permission(request.user):
        messages.error(request, 'You do not have permission to view invoices.')
        return redirect('bill_list')
    
    bill = get_object_or_404(Bill, pk=pk)
    items = bill.items.all()
    payments = bill.payments.all().order_by('-payment_date')
    
    context = {
        'bill': bill,
        'items': items,
        'payments': payments,
    }
    
    if request.GET.get('print') == '1':
        html_string = render_to_string('billing/bill_invoice.html', context)
        return HttpResponse(html_string)
    
    return render(request, 'billing/bill_invoice.html', context)
