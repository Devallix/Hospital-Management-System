from django.db import models
from django.contrib.auth.models import User


class Notification(models.Model):
    TYPE_CHOICES = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('success', 'Success'),
        ('error', 'Error'),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='info')
    link = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} -> {self.recipient}"

    @property
    def icon_class(self):
        icons = {
            'info': 'bi-info-circle',
            'warning': 'bi-exclamation-triangle',
            'success': 'bi-check-circle',
            'error': 'bi-x-circle',
        }
        return icons.get(self.notification_type, 'bi-bell')

    @property
    def icon_color_class(self):
        colors = {
            'info': 'text-info',
            'warning': 'text-warning',
            'success': 'text-success',
            'error': 'text-danger',
        }
        return colors.get(self.notification_type, 'text-secondary')
