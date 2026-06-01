"""
Healthify — Accounts Admin Registration
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Admin panel configuration for CustomUser."""

    list_display = ('username', 'email', 'full_name', 'user_type', 'city', 'is_verified', 'is_active')
    list_filter = ('user_type', 'is_verified', 'is_active', 'city')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'phone')
    ordering = ('-created_at',)

    fieldsets = UserAdmin.fieldsets + (
        ('Healthify Info', {
            'fields': ('user_type', 'phone', 'profile_picture', 'city', 'date_of_birth', 'gender', 'is_verified')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Healthify Info', {
            'fields': ('user_type', 'phone', 'city', 'first_name', 'last_name')
        }),
    )

    def save_model(self, request, obj, form, change):
        """
        Auto-sync DoctorProfile.verification_status when is_verified changes.
        This ensures doctors appear on the public listing page after admin verifies them.
        """
        super().save_model(request, obj, form, change)

        if obj.user_type == 'doctor':
            try:
                profile = obj.doctor_profile
                if obj.is_verified:
                    profile.verification_status = 'verified'
                else:
                    profile.verification_status = 'pending'
                profile.save(update_fields=['verification_status'])
            except Exception:
                pass  # DoctorProfile not yet created — no action needed
