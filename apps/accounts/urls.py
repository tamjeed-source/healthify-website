"""
Healthify — Accounts URL Configuration
"""

from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Public pages
    path('', views.home, name='home'),

    # Registration
    path('register/', views.register_choice, name='register'),
    path('register/patient/', views.register_patient, name='register_patient'),
    path('register/doctor/', views.register_doctor, name='register_doctor'),

    # Login / Logout
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard redirect (role-based)
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),

    # Profile
    path('profile/', views.profile_view, name='profile'),

    # ── Forgot Password (OTP Flow) ──
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('verify-otp/',      views.verify_otp,      name='verify_otp'),
    path('reset-password/',  views.reset_password,  name='reset_password'),
]
