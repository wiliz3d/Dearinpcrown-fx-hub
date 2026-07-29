from functools import wraps
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect


def role_required(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        @login_required(login_url='accounts:login')
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_active_staff:
                messages.error(request, "Your staff account has been disabled. Contact your administrator.")
                return redirect('accounts:login')
            if request.user.role not in allowed_roles:
                messages.error(request, "You do not have permission to access that page.")
                return redirect('dashboard:home')
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


# Matches the three roles defined in your spec's permission table
admin_required = role_required('ADMIN')
editor_required = role_required('ADMIN', 'EDITOR')
any_staff_required = role_required('ADMIN', 'EDITOR', 'VIEWER')