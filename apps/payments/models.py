"""
Healthify — Payments App Models
Demo/Simulated Payment System for FYP
"""

from django.db import models
from apps.accounts.models import CustomUser
from apps.appointments.models import Appointment
import uuid


class PaymentTransaction(models.Model):
    """Records every payment attempt and result."""

    STATUS_CHOICES = [
        ('pending',   'Pending'),
        ('success',   'Success'),
        ('failed',    'Failed'),
        ('refunded',  'Refunded'),
    ]

    METHOD_CHOICES = [
        ('card',      'Credit / Debit Card'),
        ('jazzcash',  'JazzCash'),
        ('easypaisa', 'EasyPaisa'),
        ('bank',      'Bank Transfer'),
    ]

    transaction_id  = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    appointment     = models.OneToOneField(
        Appointment, on_delete=models.CASCADE, related_name='payment'
    )
    patient         = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='payments'
    )
    amount          = models.DecimalField(max_digits=10, decimal_places=2)
    method          = models.CharField(max_length=15, choices=METHOD_CHOICES, default='card')
    status          = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    # Masked card info (never store real card data!)
    card_last4      = models.CharField(max_length=4, blank=True)
    card_brand      = models.CharField(max_length=20, blank=True)  # Visa, MasterCard
    paid_at         = models.DateTimeField(null=True, blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)

    @property
    def transaction_ref(self):
        return f"HFY-{str(self.transaction_id).upper()[:8]}"

    def __str__(self):
        return f"{self.transaction_ref} — PKR {self.amount} — {self.status}"

    class Meta:
        ordering = ['-created_at']
