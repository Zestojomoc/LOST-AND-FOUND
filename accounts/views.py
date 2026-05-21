from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import LoginForm, RegisterForm
from dashboard.utils import log_activity


def login_view(request):
    """Handle user login with email and password."""
    if request.user.is_authenticated:
        if request.user.role == 'admin':
            return redirect('dashboard:admin_dashboard')
        return redirect('items:student_dashboard')

    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                log_activity(user, 'Login', f'{user.full_name} logged in.')
                messages.success(request, f'Welcome back, {user.full_name}!')
                if user.role == 'admin':
                    return redirect('dashboard:admin_dashboard')
                return redirect('items:student_dashboard')
            else:
                messages.error(request, 'Invalid email or password. Please try again.')
    return render(request, 'accounts/login.html', {'form': form})


def register_view(request):
    """Handle student registration."""
    if request.user.is_authenticated:
        return redirect('items:student_dashboard')

    form = RegisterForm()
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            log_activity(user, 'Registration', f'New student registered: {user.full_name}')
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('accounts:login')
    return render(request, 'accounts/register.html', {'form': form})


def logout_view(request):
    """Log the user out."""
    if request.user.is_authenticated:
        log_activity(request.user, 'Logout', f'{request.user.full_name} logged out.')
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('landing')
