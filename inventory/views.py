from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from .models import InventoryCategory, InventoryItem, InventoryTransaction
from .forms import InventoryCategoryForm, InventoryItemForm, InventoryTransactionForm


def check_inventory_permission(user, require_write=False):
    if user.is_superuser:
        return True
    if hasattr(user, 'profile'):
        if require_write:
            return user.profile.role in ['admin', 'pharmacist']
        return user.profile.role in ['admin', 'pharmacist', 'doctor', 'nurse']
    return False


@login_required
def inventory_list(request):
    if not check_inventory_permission(request.user):
        messages.error(request, 'You do not have permission to access inventory.')
        return redirect('dashboard')

    category_filter = request.GET.get('category', '')
    search = request.GET.get('search', '')
    stock_filter = request.GET.get('stock', '')

    items = InventoryItem.objects.select_related('category').all()

    if category_filter:
        items = items.filter(category_id=category_filter)
    if search:
        items = items.filter(
            Q(name__icontains=search) |
            Q(supplier__icontains=search) |
            Q(location__icontains=search)
        )
    if stock_filter == 'low':
        items = [i for i in items if i.is_low_stock and i.quantity > 0]
    elif stock_filter == 'out':
        items = items.filter(quantity=0)
    elif stock_filter == 'in_stock':
        items = [i for i in items if not i.is_low_stock]

    categories = InventoryCategory.objects.all()

    context = {
        'items': items,
        'categories': categories,
        'category_filter': category_filter,
        'search': search,
        'stock_filter': stock_filter,
        'total_items': InventoryItem.objects.count(),
        'low_stock_count': sum(1 for i in InventoryItem.objects.filter(is_active=True) if i.is_low_stock),
        'out_of_stock_count': InventoryItem.objects.filter(quantity=0).count(),
        'total_stock_value': sum(i.stock_value for i in InventoryItem.objects.all()),
    }
    return render(request, 'inventory/inventory_list.html', context)


@login_required
def inventory_create(request):
    if not check_inventory_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to add inventory items.')
        return redirect('inventory_list')

    if request.method == 'POST':
        form = InventoryItemForm(request.POST)
        if form.is_valid():
            item = form.save()
            messages.success(request, f'Item "{item.name}" added successfully.')
            return redirect('inventory_detail', pk=item.pk)
    else:
        form = InventoryItemForm()

    context = {
        'form': form,
        'title': 'Add Inventory Item',
    }
    return render(request, 'inventory/inventory_form.html', context)


@login_required
def inventory_detail(request, pk):
    if not check_inventory_permission(request.user):
        messages.error(request, 'You do not have permission to view inventory items.')
        return redirect('inventory_list')

    item = get_object_or_404(InventoryItem.objects.select_related('category'), pk=pk)
    transactions = item.transactions.select_related('created_by').all()[:20]

    context = {
        'item': item,
        'transactions': transactions,
    }
    return render(request, 'inventory/inventory_detail.html', context)


@login_required
def inventory_edit(request, pk):
    if not check_inventory_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to edit inventory items.')
        return redirect('inventory_list')

    item = get_object_or_404(InventoryItem, pk=pk)

    if request.method == 'POST':
        form = InventoryItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f'Item "{item.name}" updated successfully.')
            return redirect('inventory_detail', pk=pk)
    else:
        form = InventoryItemForm(instance=item)

    context = {
        'form': form,
        'item': item,
        'title': f'Edit {item.name}',
    }
    return render(request, 'inventory/inventory_form.html', context)


@login_required
def inventory_transactions(request):
    if not check_inventory_permission(request.user):
        messages.error(request, 'You do not have permission to view transactions.')
        return redirect('dashboard')

    type_filter = request.GET.get('type', '')
    search = request.GET.get('search', '')

    transactions = InventoryTransaction.objects.select_related('item', 'created_by').all()

    if type_filter:
        transactions = transactions.filter(transaction_type=type_filter)
    if search:
        transactions = transactions.filter(
            Q(item__name__icontains=search) |
            Q(reference__icontains=search)
        )

    context = {
        'transactions': transactions,
        'type_filter': type_filter,
        'search': search,
    }
    return render(request, 'inventory/transaction_list.html', context)


@login_required
def transaction_create(request):
    if not check_inventory_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to create transactions.')
        return redirect('inventory_transactions')

    if request.method == 'POST':
        form = InventoryTransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.created_by = request.user
            transaction.save()
            messages.success(request, f'Transaction recorded: {transaction.get_transaction_type_display()} - {transaction.item.name}')
            return redirect('inventory_detail', pk=transaction.item.pk)
    else:
        form = InventoryTransactionForm()

    context = {
        'form': form,
        'title': 'Record Transaction',
    }
    return render(request, 'inventory/transaction_form.html', context)


@login_required
def category_list(request):
    if not check_inventory_permission(request.user):
        messages.error(request, 'You do not have permission to view categories.')
        return redirect('dashboard')

    categories = InventoryCategory.objects.prefetch_related('items').all()

    context = {
        'categories': categories,
    }
    return render(request, 'inventory/category_list.html', context)


@login_required
def category_create(request):
    if not check_inventory_permission(request.user, require_write=True):
        messages.error(request, 'You do not have permission to create categories.')
        return redirect('category_list')

    if request.method == 'POST':
        form = InventoryCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category created successfully.')
            return redirect('category_list')
    else:
        form = InventoryCategoryForm()

    context = {
        'form': form,
        'title': 'Add Category',
    }
    return render(request, 'inventory/inventory_form.html', context)
