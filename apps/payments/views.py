"""
Healthify — Payments Views
Demo/Simulated Payment System for FYP
Flow: pay → process (2s delay) → receipt
"""

import time
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from apps.appointments.models import Appointment
from .models import PaymentTransaction


@login_required
def payment_page(request, appointment_pk):
    """Show payment form for an appointment."""
    appointment = get_object_or_404(Appointment, pk=appointment_pk, patient=request.user)

    # Already paid?
    if hasattr(appointment, 'payment') and appointment.payment.status == 'success':
        return redirect('payments:receipt', pk=appointment.payment.pk)

    # Already cancelled?
    if appointment.status == 'cancelled':
        messages.error(request, 'This appointment has been cancelled.')
        return redirect('appointments:my_appointments')

    context = {
        'appointment': appointment,
        'doctor': appointment.doctor,
        'amount': appointment.doctor.consultation_fee,
    }
    return render(request, 'payments/payment.html', context)


@login_required
def process_payment(request, appointment_pk):
    """Simulate payment processing and save transaction."""
    if request.method != 'POST':
        return redirect('payments:pay', appointment_pk=appointment_pk)

    appointment = get_object_or_404(Appointment, pk=appointment_pk, patient=request.user)

    # Get form data
    method      = request.POST.get('payment_method', 'card')
    card_number = request.POST.get('card_number', '').replace(' ', '')
    card_last4  = card_number[-4:] if len(card_number) >= 4 else '0000'
    card_brand  = _detect_card_brand(card_number)

    # Simulate "processing" — 1.5s delay
    time.sleep(1.5)

    # Always succeeds in demo mode
    txn, created = PaymentTransaction.objects.get_or_create(
        appointment=appointment,
        defaults={
            'patient':    request.user,
            'amount':     appointment.doctor.consultation_fee,
            'method':     method,
            'status':     'success',
            'card_last4': card_last4,
            'card_brand': card_brand,
            'paid_at':    timezone.now(),
        }
    )

    if not created:
        txn.status     = 'success'
        txn.paid_at    = timezone.now()
        txn.card_last4 = card_last4
        txn.card_brand = card_brand
        txn.method     = method
        txn.save()

    # Update appointment payment status
    appointment.payment_status = 'paid'
    appointment.save(update_fields=['payment_status'])

    return redirect('payments:receipt', pk=txn.pk)


@login_required
def receipt(request, pk):
    """Show payment receipt."""
    txn = get_object_or_404(PaymentTransaction, pk=pk, patient=request.user)
    return render(request, 'payments/receipt.html', {'txn': txn})


@login_required
def payment_history(request):
    """Patient payment history."""
    payments = PaymentTransaction.objects.filter(patient=request.user).select_related('appointment')
    return render(request, 'payments/history.html', {'payments': payments})


# ── Helpers ─────────────────────────────────────────────────────────────────

def _detect_card_brand(number):
    """Detect card brand from first digit."""
    if number.startswith('4'):
        return 'Visa'
    if number.startswith(('51','52','53','54','55')):
        return 'MasterCard'
    if number.startswith(('34','37')):
        return 'Amex'
    return 'Card'
