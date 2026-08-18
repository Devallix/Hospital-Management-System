from django.db import models
from django.contrib.auth.models import User
from patients.models import Patient
from doctors.models import Doctor
from appointments.models import Appointment

class LabTestType(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    normal_range = models.CharField(max_length=200, blank=True)
    unit = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

class LabOrder(models.Model):
    STATUS_CHOICES = [('pending', 'Pending'), ('in_progress', 'In Progress'), ('completed', 'Completed'), ('cancelled', 'Cancelled')]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='lab_orders')
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True)
    appointment = models.ForeignKey(Appointment, on_delete=models.SET_NULL, null=True, blank=True)
    test_types = models.ManyToManyField(LabTestType, related_name='orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    ordered_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-ordered_at']

    def __str__(self):
        return f"Lab Order #{self.pk} - {self.patient}"

    @property
    def status_badge_class(self):
        colors = {
            'pending': 'bg-warning text-dark',
            'in_progress': 'bg-info',
            'completed': 'bg-success',
            'cancelled': 'bg-danger',
        }
        return colors.get(self.status, 'bg-secondary')

class LabReport(models.Model):
    lab_order = models.ForeignKey(LabOrder, on_delete=models.CASCADE, related_name='reports')
    test_type = models.ForeignKey(LabTestType, on_delete=models.CASCADE)
    result_value = models.CharField(max_length=200, blank=True)
    result_text = models.TextField(blank=True)
    reference_range = models.CharField(max_length=200, blank=True)
    unit = models.CharField(max_length=50, blank=True)
    is_normal = models.BooleanField(null=True)
    file = models.FileField(upload_to='lab_reports/', blank=True)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.test_type.name} - {self.lab_order.patient}"
