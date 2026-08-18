from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Floor, Room, Bed
from .forms import FloorForm, RoomForm, BedForm
from accounts.decorators import admin_required


@login_required
def floor_list(request):
    floors = Floor.objects.all()
    rooms = Room.objects.select_related('floor', 'department').all()

    floor_data = []
    for floor in floors:
        floor_rooms = rooms.filter(floor=floor)
        floor_data.append({
            'floor': floor,
            'rooms': floor_rooms,
            'total_rooms': floor_rooms.count(),
            'available': floor_rooms.filter(status='available').count(),
            'occupied': floor_rooms.filter(status='occupied').count(),
        })

    context = {
        'floor_data': floor_data,
        'total_floors': floors.count(),
        'total_rooms': rooms.count(),
        'available_rooms': rooms.filter(status='available').count(),
        'occupied_rooms': rooms.filter(status='occupied').count(),
    }
    return render(request, 'rooms/floor_list.html', context)


@login_required
@admin_required
def floor_create(request):
    if request.method == 'POST':
        form = FloorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Floor created successfully.')
            return redirect('floor_list')
    else:
        form = FloorForm()
    context = {
        'form': form,
        'title': 'Add Floor',
    }
    return render(request, 'rooms/floor_form.html', context)


@login_required
@admin_required
def floor_edit(request, pk):
    floor = get_object_or_404(Floor, pk=pk)
    if request.method == 'POST':
        form = FloorForm(request.POST, instance=floor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Floor updated successfully.')
            return redirect('floor_list')
    else:
        form = FloorForm(instance=floor)
    context = {
        'form': form,
        'floor': floor,
        'title': 'Edit Floor',
    }
    return render(request, 'rooms/floor_form.html', context)


@login_required
@admin_required
def floor_delete(request, pk):
    floor = get_object_or_404(Floor, pk=pk)
    if request.method == 'POST':
        floor.delete()
        messages.success(request, 'Floor deleted successfully.')
        return redirect('floor_list')
    return render(request, 'rooms/floor_confirm_delete.html', {'floor': floor})


@login_required
def room_list(request):
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    type_filter = request.GET.get('type', '')
    floor_filter = request.GET.get('floor', '')
    view_mode = request.GET.get('view', 'grid')

    rooms = Room.objects.select_related('floor', 'department').all()

    if query:
        rooms = rooms.filter(
            Q(room_number__icontains=query) |
            Q(department__name__icontains=query)
        )
    if status_filter:
        rooms = rooms.filter(status=status_filter)
    if type_filter:
        rooms = rooms.filter(room_type=type_filter)
    if floor_filter:
        rooms = rooms.filter(floor__id=floor_filter)

    floors = Floor.objects.all()

    context = {
        'rooms': rooms,
        'floors': floors,
        'query': query,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'floor_filter': floor_filter,
        'view_mode': view_mode,
        'total_rooms': Room.objects.count(),
        'available_rooms': Room.objects.filter(status='available').count(),
        'occupied_rooms': Room.objects.filter(status='occupied').count(),
        'maintenance_rooms': Room.objects.filter(status='maintenance').count(),
        'room_types': Room.ROOM_TYPE_CHOICES,
        'status_choices': Room.STATUS_CHOICES,
    }
    return render(request, 'rooms/room_list.html', context)


@login_required
@admin_required
def room_create(request):
    if request.method == 'POST':
        form = RoomForm(request.POST)
        if form.is_valid():
            room = form.save()
            for i in range(1, room.bed_capacity + 1):
                Bed.objects.create(
                    room=room,
                    bed_number=f"B{i}",
                    status='available'
                )
            messages.success(request, f'Room {room.room_number} created with {room.bed_capacity} beds.')
            return redirect('room_list')
    else:
        form = RoomForm()
    context = {
        'form': form,
        'title': 'Add Room',
    }
    return render(request, 'rooms/room_form.html', context)


@login_required
@admin_required
def room_edit(request, pk):
    room = get_object_or_404(Room, pk=pk)
    if request.method == 'POST':
        form = RoomForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            messages.success(request, f'Room {room.room_number} updated successfully.')
            return redirect('room_list')
    else:
        form = RoomForm(instance=room)
    context = {
        'form': form,
        'room': room,
        'title': f'Edit Room {room.room_number}',
    }
    return render(request, 'rooms/room_form.html', context)


@login_required
def room_detail(request, pk):
    room = get_object_or_404(Room.objects.select_related('floor', 'department'), pk=pk)
    beds = room.beds.select_related('patient').all()
    context = {
        'room': room,
        'beds': beds,
    }
    return render(request, 'rooms/room_detail.html', context)


@login_required
def bed_list(request):
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    room_filter = request.GET.get('room', '')

    beds = Bed.objects.select_related('room', 'patient').all()

    if query:
        beds = beds.filter(
            Q(bed_number__icontains=query) |
            Q(room__room_number__icontains=query) |
            Q(patient__first_name__icontains=query) |
            Q(patient__last_name__icontains=query)
        )
    if status_filter:
        beds = beds.filter(status=status_filter)
    if room_filter:
        beds = beds.filter(room__id=room_filter)

    rooms = Room.objects.all()

    context = {
        'beds': beds,
        'rooms': rooms,
        'query': query,
        'status_filter': status_filter,
        'room_filter': room_filter,
        'total_beds': Bed.objects.count(),
        'available_beds': Bed.objects.filter(status='available').count(),
        'occupied_beds': Bed.objects.filter(status='occupied').count(),
        'status_choices': Bed.STATUS_CHOICES,
    }
    return render(request, 'rooms/bed_list.html', context)


@login_required
@admin_required
def bed_manage(request, pk):
    bed = get_object_or_404(Bed, pk=pk)
    if request.method == 'POST':
        form = BedForm(request.POST, instance=bed)
        if form.is_valid():
            form.save()
            messages.success(request, f'Bed {bed.bed_number} updated successfully.')
            return redirect('bed_list')
    else:
        form = BedForm(instance=bed)
    context = {
        'form': form,
        'bed': bed,
        'title': f'Edit Bed {bed.bed_number}',
    }
    return render(request, 'rooms/bed_form.html', context)
