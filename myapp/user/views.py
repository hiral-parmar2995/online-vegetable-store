# user/views.py

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .forms import RegistrationForm, LoginForm
from django.core.mail import send_mail, BadHeaderError
from django.db import transaction
import random


def generate_otp():
    """Generate a 6-digit random OTP."""
    return str(random.randint(100000, 999999))

def register(request):
    try:
        if request.method == 'POST':
            print("POST request received")
            form = RegistrationForm(request.POST)
            if form.is_valid():
                print("Form is valid")
                form.save()
                otp = generate_otp()  # Generate OTP
                subject = "Your OTP"
                message = f"Your OTP is: {otp}"
                recipient_email = form.cleaned_data['email']
                
                try:
                    send_mail(subject, message, "your_email@example.com", [recipient_email])
                    print(f"OTP sent to {recipient_email}: {otp}")  
                    request.session['otp'] = otp
                    return redirect('login')  
                except BadHeaderError:
                    print("BadHeaderError occurred")
                    return render(request, 'error.html', {"error": "Invalid header found."})
                except Exception as e:
                    print(f"Error sending email: {e}")  
                    return render(request, 'error.html', {"error": "Error sending email."})
            else:
                print("Form is not valid")
        else:
            form = RegistrationForm()
        return render(request, 'user/register.html', {"form": form})

    except Exception as e:
        transaction.set_rollback(True)
        print(f"Error during registration: {e}")  # Debugging line
        return render(request, 'user/error.html', {"error": "Something went wrong."})

def user_login(request):
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('index')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid form data.")
    else:
        form = LoginForm()
    return render(request, 'user/login.html', {'form': form})


@login_required
def user_logout(request):
    logout(request)
    return redirect('login')

@login_required
def index(request):
    return render(request, 'demoapp/index.html')

@login_required
def another_protected_view(request):
    return render(request, 'demoapp/another_view.html')

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important for keeping the user logged in after changing password
            messages.success(request, 'Your password was successfully updated!')
            return redirect('change_password')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'change_password.html', {'form': form})
