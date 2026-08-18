from django.db import models
from django.contrib.auth.models import User
from departments.models import Department
from accounts.models import UserProfile


class Staff(models.Model):
    SHIFT_CHOICES = [
        ('morning', 'Morning'),
        ('afternoon', 'Afternoon'),
        ('night', 'Night'),
    ]

    user_profile = models.OneToOneField(UserProfile, on_delete=models.CASCADE, related_name='staff_record')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='staff')
    designation = models.CharField(max_length=200)
    salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    joining_date = models.DateField()
    shift = models.CharField(max_length=20, choices=SHIFT_CHOICES, default='morning')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-joining_date']

    def __str__(self):
        return f"{self.user_profile.full_name} - {self.designation}"

    @property
    def shift_badge_class(self):
        colors = {
            'morning': 'bg-warning text-dark',
            'afternoon': 'bg-info',
            'night': 'bg-dark',
        }
        return colors.get(self.shift, 'bg-secondary')


class Leave(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='leaves')
    leave_type = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_leaves')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.staff} - {self.leave_type} ({self.start_date} to {self.end_date})"

    @property
    def status_badge_class(self):
        colors = {
            'pending': 'bg-warning text-dark',
            'approved': 'bg-success',
            'rejected': 'bg-danger',
        }
        return colors.get(self.status, 'bg-secondary')

    @property
    def duration_days(self):
        return (self.end_date - self.start_date).days + 1
