"""
Healthify — Accounts Views
Handles: Home, Register, Login, Logout, Profile, Forgot Password OTP
"""

import random
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .forms import PatientRegistrationForm, DoctorRegistrationForm, HealthifyLoginForm, ProfileUpdateForm
from .models import CustomUser, PasswordResetOTP


def home(request):
    """Public home page with hero banner."""
    return render(request, 'home.html')


def register_choice(request):
    """Page to choose registration type: Patient or Doctor."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')
    return render(request, 'accounts/register_choice.html')


def register_patient(request):
    """Patient registration view."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')

    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to Healthify, {user.first_name}! Your account has been created.')
            return redirect('accounts:dashboard_redirect')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PatientRegistrationForm()

    return render(request, 'accounts/register_patient.html', {'form': form})


def register_doctor(request):
    """Doctor registration view."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')

    if request.method == 'POST':
        form = DoctorRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f'Welcome Dr. {user.first_name}! Your account is pending admin verification. '
                'You will be notified once verified.'
            )
            return redirect('accounts:dashboard_redirect')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = DoctorRegistrationForm()

    return render(request, 'accounts/register_doctor.html', {'form': form})


def login_view(request):
    """Login view for all user types."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')

    if request.method == 'POST':
        form = HealthifyLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            # Redirect to next page if specified, else role-based redirect
            next_url = request.GET.get('next', '')
            if next_url:
                return redirect(next_url)
            return redirect('accounts:dashboard_redirect')
        else:
            messages.error(request, 'Invalid username or password. Please try again.')
    else:
        form = HealthifyLoginForm(request)

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Logout view."""
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out successfully.')
    return redirect('accounts:home')


@login_required
def dashboard_redirect(request):
    """Redirect user to appropriate dashboard based on role."""
    user = request.user
    if user.is_admin_user or user.is_staff:
        return redirect('dashboard:admin_home')
    elif user.is_doctor:
        return redirect('doctors:dashboard')
    else:
        return redirect('dashboard:patient_home')


@login_required
def profile_view(request):
    """View and update user profile."""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})


# ─────────────────────────────────────────────
# FORGOT PASSWORD — Step 1: Enter Email → Send OTP
# ─────────────────────────────────────────────
def forgot_password(request):
    """Step 1 — User enters email, system sends 6-digit OTP."""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()

        try:
            user = CustomUser.objects.get(email__iexact=email)
        except CustomUser.DoesNotExist:
            messages.error(request, 'No account found with this email address.')
            return render(request, 'accounts/forgot_password.html')

        # Generate 6-digit OTP
        otp_code = str(random.randint(100000, 999999))

        # Save to DB (invalidate old ones first)
        PasswordResetOTP.objects.filter(user=user, is_used=False).update(is_used=True)
        PasswordResetOTP.objects.create(user=user, otp=otp_code)

        # Send email
        try:
            send_mail(
                subject='🔐 Healthify — Your Password Reset OTP',
                message=(
                    f'Hello {user.first_name or user.username},\n\n'
                    f'Your OTP for password reset is:\n\n'
                    f'  {otp_code}\n\n'
                    f'This OTP is valid for 10 minutes only.\n'
                    f'If you did not request this, please ignore this email.\n\n'
                    f'— Healthify Team'
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception as e:
            messages.error(request, f'Failed to send email. Please try again. ({e})')
            return render(request, 'accounts/forgot_password.html')

        # Store email in session for next steps
        request.session['otp_email'] = user.email
        messages.success(request, f'OTP sent to {email}. Check your inbox!')
        return redirect('accounts:verify_otp')

    return render(request, 'accounts/forgot_password.html')


# ─────────────────────────────────────────────
# FORGOT PASSWORD — Step 2: Enter OTP
# ─────────────────────────────────────────────
def verify_otp(request):
    """Step 2 — User enters the OTP received via email."""
    email = request.session.get('otp_email')
    if not email:
        return redirect('accounts:forgot_password')

    if request.method == 'POST':
        entered_otp = request.POST.get('otp', '').strip()

        try:
            user = CustomUser.objects.get(email=email)
            otp_obj = PasswordResetOTP.objects.filter(
                user=user, otp=entered_otp, is_used=False
            ).latest('created_at')
        except (CustomUser.DoesNotExist, PasswordResetOTP.DoesNotExist):
            messages.error(request, 'Invalid OTP. Please try again.')
            return render(request, 'accounts/verify_otp.html', {'email': email})

        if otp_obj.is_expired:
            messages.error(request, 'OTP has expired. Please request a new one.')
            return redirect('accounts:forgot_password')

        # Mark OTP used + store verified flag in session
        otp_obj.is_used = True
        otp_obj.save()
        request.session['otp_verified'] = True
        messages.success(request, 'OTP verified! Now set your new password.')
        return redirect('accounts:reset_password')

    return render(request, 'accounts/verify_otp.html', {'email': email})


# ─────────────────────────────────────────────
# FORGOT PASSWORD — Step 3: Set New Password
# ─────────────────────────────────────────────
def reset_password(request):
    """Step 3 — User sets new password after OTP verified."""
    email   = request.session.get('otp_email')
    verified = request.session.get('otp_verified')

    if not email or not verified:
        return redirect('accounts:forgot_password')

    if request.method == 'POST':
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if len(password1) < 8:
            messages.error(request, 'Password must be at least 8 characters.')
            return render(request, 'accounts/reset_password.html')

        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/reset_password.html')

        try:
            user = CustomUser.objects.get(email=email)
            user.set_password(password1)
            user.save()
        except CustomUser.DoesNotExist:
            return redirect('accounts:forgot_password')

        # Clear session
        del request.session['otp_email']
        del request.session['otp_verified']

        messages.success(request, '✅ Password reset successful! Please login with your new password.')
        return redirect('accounts:login')

    return render(request, 'accounts/reset_password.html')
