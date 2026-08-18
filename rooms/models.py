from django.db import models
from departments.models import Department


class Floor(models.Model):
    number = models.PositiveIntegerField()
    name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['number']

    def __str__(self):
        return f"Floor {self.number} - {self.name}"


class Room(models.Model):
    ROOM_TYPE_CHOICES = [
        ('general', 'General'),
        ('semi_private', 'Semi-Private'),
        ('private', 'Private'),
        ('icu', 'ICU'),
        ('operation_theater', 'Operation Theater'),
        ('emergency', 'Emergency'),
    ]
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('maintenance', 'Maintenance'),
        ('reserved', 'Reserved'),
    ]

    room_number = models.CharField(max_length=20)
    floor = models.ForeignKey(Floor, on_delete=models.SET_NULL, null=True, related_name='rooms')
    room_type = models.CharField(max_length=20, choices=ROOM_TYPE_CHOICES, default='general')
    bed_capacity = models.PositiveIntegerField(default=1)
    current_occupancy = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['room_number']

    def __str__(self):
        return f"Room {self.room_number} ({self.get_room_type_display()})"

    @property
    def available_beds(self):
        return self.bed_capacity - self.current_occupancy

    @property
    def status_badge_class(self):
        colors = {
            'available': 'bg-success',
            'occupied': 'bg-danger',
            'maintenance': 'bg-warning text-dark',
            'reserved': 'bg-info',
        }
        return colors.get(self.status, 'bg-secondary')

    @property
    def room_type_badge_class(self):
        colors = {
            'general': 'bg-primary',
            'semi_private': 'bg-info',
            'private': 'bg-purple',
            'icu': 'bg-danger',
            'operation_theater': 'bg-dark',
            'emergency': 'bg-warning text-dark',
        }
        return colors.get(self.room_type, 'bg-secondary')


class Bed(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('maintenance', 'Maintenance'),
    ]

    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='beds')
    bed_number = models.CharField(max_length=20)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    patient = models.ForeignKey('patients.Patient', on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['room', 'bed_number']

    def __str__(self):
        return f"Bed {self.bed_number} in Room {self.room.room_number}"

    @property
    def status_badge_class(self):
        colors = {
            'available': 'bg-success',
            'occupied': 'bg-danger',
            'maintenance': 'bg-warning text-dark',
        }
        return colors.get(self.status, 'bg-secondary')
