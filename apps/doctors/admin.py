from django.contrib import admin
from .models import Specialty, DoctorProfile, DoctorAvailability, DoctorReview


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('icon', 'name', 'is_active')
    list_editable = ('is_active',)
    search_fields = ('name',)


class DoctorAvailabilityInline(admin.TabularInline):
    model = DoctorAvailability
    extra = 1


class DoctorReviewInline(admin.TabularInline):
    model = DoctorReview
    extra = 0
    readonly_fields = ('patient', 'rating', 'comment', 'created_at')


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'specialty', 'verification_status',
                    'consultation_fee', 'experience_years', 'is_available_today')
    list_filter = ('verification_status', 'specialty', 'is_available_today')
    search_fields = ('user__first_name', 'user__last_name', 'clinic_name')
    list_editable = ('verification_status', 'is_available_today')
    inlines = [DoctorAvailabilityInline, DoctorReviewInline]
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Doctor Info', {
            'fields': ('user', 'specialty', 'qualification', 'experience_years', 'bio')
        }),
        ('Clinic Details', {
            'fields': ('clinic_name', 'clinic_address', 'consultation_fee')
        }),
        ('Status', {
            'fields': ('verification_status', 'is_available_today', 'total_patients')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(DoctorReview)
class DoctorReviewAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'patient', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('doctor__user__first_name', 'patient__username')
