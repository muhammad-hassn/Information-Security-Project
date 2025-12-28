from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django_ratelimit.decorators import ratelimit
from django.db import DatabaseError
from .forms import CustomUserCreationForm

def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                login(request, user)
                messages.success(request, "Account created successfully!")
                return redirect('dashboard')
            except DatabaseError:
                messages.error(request, "A database error occurred. Please try again later.")
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@ratelimit(key='ip', rate='5/m', block=False)
def login_view(request):
    """
    Secure login view with 5 attempts per minute rate limiting.
    Handles ratelimiting gracefully to avoids 403 Forbidden pages.
    """
    is_blocked = getattr(request, 'limited', False)
    
    if request.method == 'POST':
        if is_blocked:
            messages.error(request, "Too many login attempts. Please wait a minute before trying again.")
            return render(request, 'registration/login.html', {
                'form': AuthenticationForm(),
                'is_blocked': True
            })

        form = AuthenticationForm(request, data=request.POST)
        try:
            if form.is_valid():
                user = form.get_user()
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid username or password.")
        except (DatabaseError, Exception):
            messages.error(request, "An unexpected error occurred. Please try again.")
    else:
        form = AuthenticationForm()
    
    return render(request, 'registration/login.html', {
        'form': form,
        'is_blocked': is_blocked
    })

@login_required
def dashboard(request):
    return render(request, 'dashboard.html')
