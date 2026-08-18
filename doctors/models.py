from django.db import models
from django.contrib.auth.models import User
from departments.models import Department


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='doctors')
    specialization = models.CharField(max_length=200)
    qualification = models.CharField(max_length=200, blank=True)
    experience_years = models.PositiveIntegerField(default=0)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    license_number = models.CharField(max_length=100, blank=True)
    available_days = models.CharField(max_length=200, default='Mon,Tue,Wed,Thu,Fri')
    available_from = models.TimeField(default='09:00')
    available_to = models.TimeField(default='17:00')
    bio = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['user__first_name']

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} - {self.specialization}"

    @property
    def full_name(self):
        return f"Dr. {self.user.get_full_name()}"

    @property
    def initials(self):
        return f"D{self.user.first_name[:1]}{self.user.last_name[:1]}".upper()
