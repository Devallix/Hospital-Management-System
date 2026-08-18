from django.db import models
from django.contrib.auth.models import User
from patients.models import Patient
from doctors.models import Doctor
from rooms.models import Room

class Admission(models.Model):
    ADMISSION_TYPE_CHOICES = [('emergency', 'Emergency'), ('planned', 'Planned'), ('transfer', 'Transfer')]
    STATUS_CHOICES = [('admitted', 'Admitted'), ('discharged', 'Discharged'), ('transferred', 'Transferred')]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='admissions')
    room = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True)
    admitting_doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True)
    admission_date = models.DateTimeField(auto_now_add=True)
    discharge_date = models.DateTimeField(null=True, blank=True)
    admission_type = models.CharField(max_length=20, choices=ADMISSION_TYPE_CHOICES, default='planned')
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='admitted')
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    class Meta:
        ordering = ['-admission_date']

    def __str__(self):
        return f"Admission #{self.pk} - {self.patient}"

    @property
    def status_badge_class(self):
        colors = {
            'admitted': 'bg-success',
            'discharged': 'bg-secondary',
            'transferred': 'bg-info',
        }
        return colors.get(self.status, 'bg-secondary')

    @property
    def admission_type_badge_class(self):
        colors = {
            'emergency': 'bg-danger',
            'planned': 'bg-primary',
            'transfer': 'bg-warning text-dark',
        }
        return colors.get(self.admission_type, 'bg-secondary')

class WalkIn(models.Model):
    STATUS_CHOICES = [('waiting', 'Waiting'), ('in_progress', 'In Progress'), ('completed', 'Completed')]

    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, blank=True)
    purpose = models.TextField()
    assigned_to = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='waiting')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.purpose[:50]}"

    @property
    def status_badge_class(self):
        colors = {
            'waiting': 'bg-warning text-dark',
            'in_progress': 'bg-info',
            'completed': 'bg-success',
        }
        return colors.get(self.status, 'bg-secondary')
