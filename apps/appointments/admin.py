from django.contrib import admin
from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'appointment_date', 'appointment_time',
                    'status', 'payment_status', 'consultation_fee')
    list_filter = ('status', 'payment_status', 'appointment_date')
    search_fields = ('patient__username', 'doctor__user__first_name', 'doctor__user__last_name')
    list_editable = ('status', 'payment_status')
    date_hierarchy = 'appointment_date'
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Booking Info', {'fields': ('patient', 'doctor', 'appointment_date', 'appointment_time', 'reason')}),
        ('Status', {'fields': ('status', 'notes')}),
        ('Payment', {'fields': ('payment_status', 'consultation_fee')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
