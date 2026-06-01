"""
Healthify — Appointments App Models
Real-time appointment booking system
"""

from django.db import models
from apps.accounts.models import CustomUser
from apps.doctors.models import DoctorProfile


class Appointment(models.Model):
    """Core appointment booking model."""

    STATUS_CHOICES = [
        ('pending',   'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show',   'No Show'),
    ]

    PAYMENT_STATUS = [
        ('unpaid',  'Unpaid'),
        ('paid',    'Paid'),
        ('refunded','Refunded'),
    ]

    patient = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE,
        related_name='appointments', limit_choices_to={'user_type': 'patient'}
    )
    doctor = models.ForeignKey(
        DoctorProfile, on_delete=models.CASCADE,
        related_name='appointments'
    )
    appointment_date   = models.DateField()
    appointment_time   = models.TimeField()
    status             = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    reason             = models.TextField(blank=True, help_text='Reason for visit / symptoms')
    notes              = models.TextField(blank=True, help_text='Doctor notes after appointment')
    payment_status     = models.CharField(max_length=10, choices=PAYMENT_STATUS, default='unpaid')
    consultation_fee   = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    created_at         = models.DateTimeField(auto_now_add=True)
    updated_at         = models.DateTimeField(auto_now=True)

    # ---- helpers ----
    @property
    def is_upcoming(self):
        from django.utils import timezone
        import datetime
        today = timezone.localdate()
        if self.appointment_date > today:
            return True
        if self.appointment_date == today and self.appointment_time > timezone.localtime().time():
            return True
        return False

    @property
    def status_color(self):
        return {
            'pending':   'warning',
            'confirmed': 'primary',
            'completed': 'success',
            'cancelled': 'danger',
            'no_show':   'secondary',
        }.get(self.status, 'secondary')

    def __str__(self):
        return (f"Appointment: {self.patient.username} → "
                f"{self.doctor.full_name} on {self.appointment_date} at {self.appointment_time}")

    class Meta:
        ordering = ['-appointment_date', '-appointment_time']
