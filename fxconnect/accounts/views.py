from django.contrib.auth import views as auth_views, logout
from django.shortcuts import redirect
from django.contrib import messages
from .forms import StaffLoginForm


class StaffLoginView(auth_views.LoginView):
    template_name = 'accounts/login.html'
    authentication_form = StaffLoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        user = form.get_user()
        if not user.is_active_staff:
            messages.error(self.request, "Your staff account has been disabled. Contact your administrator.")
            return self.form_invalid(form)
        return super().form_valid(form)


def staff_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('core:home')