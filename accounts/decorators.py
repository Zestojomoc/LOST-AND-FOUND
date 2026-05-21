from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def student_required(view_func):
    """Decorator that ensures the user is logged in and has the student role."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please log in to access this page.')
            return redirect('accounts:login')
        if request.user.role != 'student':
            messages.error(request, 'Access denied. This page is for students only.')
            return redirect('landing')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """Decorator that ensures the user is logged in and has the admin role."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please log in to access this page.')
            return redirect('accounts:login')
        if request.user.role != 'admin':
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('landing')
        return view_func(request, *args, **kwargs)
    return wrapper
