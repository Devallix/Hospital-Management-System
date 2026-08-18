from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def role_required(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if not hasattr(request.user, 'profile'):
                messages.error(request, 'No profile found. Contact administrator.')
                return redirect('login')
            if request.user.profile.role not in allowed_roles:
                messages.error(request, 'You do not have permission to access this page.')
                return redirect('dashboard')
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


def admin_required(view_func):
    return role_required('admin')(view_func)


def admin_or_accountant(view_func):
    return role_required('admin', 'accountant')(view_func)


def doctor_required(view_func):
    return role_required('admin', 'doctor')(view_func)


def nurse_required(view_func):
    return role_required('admin', 'nurse')(view_func)


def receptionist_required(view_func):
    return role_required('admin', 'receptionist')(view_func)


def pharmacist_required(view_func):
    return role_required('admin', 'pharmacist')(view_func)
