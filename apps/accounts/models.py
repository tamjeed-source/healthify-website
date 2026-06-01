"""
Healthify — Custom User Model
Supports 3 user types: Patient, Doctor, Admin
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """
    Extended User model for Healthify.
    Replaces Django's default User with role-based access.
    """

    USER_TYPE_CHOICES = [
        ('patient', 'Patient'),
        ('doctor', 'Doctor'),
        ('admin', 'Admin'),
    ]

    # Email is now used for login instead of username
    email = models.EmailField(unique=True, blank=False, null=False)

    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES,
        default='patient',
        verbose_name='User Type'
    )
    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        verbose_name='Phone Number'
    )
    profile_picture = models.ImageField(
        upload_to='profile_pics/',
        blank=True,
        null=True,
        verbose_name='Profile Picture'
    )
    city = models.CharField(
        max_length=100,
        default='Kharian',
        verbose_name='City'
    )
    date_of_birth = models.DateField(
        blank=True,
        null=True,
        verbose_name='Date of Birth'
    )
    gender = models.CharField(
        max_length=10,
        choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')],
        blank=True,
        null=True,
        verbose_name='Gender'
    )
    is_verified = models.BooleanField(
        default=False,
        verbose_name='Is Verified'
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # -------------------------------------------------------------------------
    # Helper Properties
    # -------------------------------------------------------------------------
    @property
    def is_patient(self):
        return self.user_type == 'patient'

    @property
    def is_doctor(self):
        return self.user_type == 'doctor'

    @property
    def is_admin_user(self):
        return self.user_type == 'admin'

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    def __str__(self):
        return f"{self.full_name} ({self.get_user_type_display()})"

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']


class PasswordResetOTP(models.Model):
    """Stores 6-digit OTP for password reset. Expires in 10 minutes."""
    user       = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='otp_requests')
    otp        = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used    = models.BooleanField(default=False)

    @property
    def is_expired(self):
        from django.utils import timezone
        from datetime import timedelta
        return timezone.now() > self.created_at + timedelta(minutes=10)

    def __str__(self):
        return f"OTP for {self.user.email} — {'Used' if self.is_used else 'Active'}"

    class Meta:
        ordering = ['-created_at']
