from django.shortcuts import redirect
from django.urls import reverse


class RoleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            if not hasattr(request.user, 'profile'):
                from .models import UserProfile
                UserProfile.objects.get_or_create(user=request.user, defaults={'role': 'admin'})
            request.user_role = request.user.profile.role
        else:
            request.user_role = None

        response = self.get_response(request)
        return response
