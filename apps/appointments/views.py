"""
Healthify — Appointments Views
Book, View, Cancel, Doctor management
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from apps.doctors.models import DoctorProfile
from .models import Appointment
from .forms import AppointmentBookingForm, DoctorNotesForm


@login_required
def book_appointment(request, doctor_id):
    """Patient books an appointment with a doctor."""
    if not request.user.is_patient:
        messages.error(request, 'Only patients can book appointments.')
        return redirect('accounts:home')

    doctor = get_object_or_404(DoctorProfile, pk=doctor_id, verification_status='verified')

    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user
            appointment.doctor = doctor
            appointment.status = 'pending'
            appointment.consultation_fee = doctor.consultation_fee
            appointment.save()
            messages.success(
                request,
                f'Appointment booked with {doctor.full_name} on '
                f'{appointment.appointment_date} at {appointment.appointment_time.strftime("%I:%M %p")}!'
            )
            return redirect('appointments:detail', pk=appointment.pk)
    else:
        form = AppointmentBookingForm()

    availability = doctor.availability.filter(is_available=True)
    context = {
        'doctor': doctor,
        'form': form,
        'availability': availability,
        'today': timezone.localdate().isoformat(),
    }
    return render(request, 'appointments/book.html', context)


@login_required
def my_appointments(request):
    """Patient views their own appointments."""
    if request.user.is_doctor:
        return redirect('appointments:doctor_appointments')

    appointments = Appointment.objects.filter(
        patient=request.user
    ).select_related('doctor', 'doctor__user', 'doctor__specialty')

    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        appointments = appointments.filter(status=status_filter)

    context = {
        'appointments': appointments,
        'status_filter': status_filter,
        'upcoming_count': appointments.filter(status__in=['pending', 'confirmed']).count(),
        'completed_count': appointments.filter(status='completed').count(),
    }
    return render(request, 'appointments/my_appointments.html', context)


@login_required
def doctor_appointments(request):
    """Doctor views all their patient appointments."""
    if not request.user.is_doctor:
        return redirect('appointments:my_appointments')

    try:
        doctor_profile = request.user.doctor_profile
    except Exception:
        messages.error(request, 'Doctor profile not found.')
        return redirect('doctors:dashboard')

    appointments = Appointment.objects.filter(
        doctor=doctor_profile
    ).select_related('patient')

    status_filter = request.GET.get('status', '')
    if status_filter:
        appointments = appointments.filter(status=status_filter)

    context = {
        'appointments': appointments,
        'status_filter': status_filter,
        'today': timezone.localdate(),
        'pending_count': appointments.filter(status='pending').count(),
        'today_count': appointments.filter(appointment_date=timezone.localdate()).count(),
    }
    return render(request, 'appointments/doctor_appointments.html', context)


@login_required
def appointment_detail(request, pk):
    """Detail view for a single appointment."""
    appointment = get_object_or_404(Appointment, pk=pk)

    # Access control
    is_patient_owner = (request.user == appointment.patient)
    is_doctor_owner = (hasattr(request.user, 'doctor_profile') and
                       request.user.doctor_profile == appointment.doctor)

    if not (is_patient_owner or is_doctor_owner or request.user.is_staff):
        messages.error(request, 'Access denied.')
        return redirect('accounts:home')

    notes_form = None
    if is_doctor_owner and request.method == 'POST':
        notes_form = DoctorNotesForm(request.POST, instance=appointment)
        if notes_form.is_valid():
            notes_form.save()
            messages.success(request, 'Appointment updated successfully!')
            return redirect('appointments:detail', pk=pk)
    elif is_doctor_owner:
        notes_form = DoctorNotesForm(instance=appointment)

    context = {
        'appointment': appointment,
        'notes_form': notes_form,
        'is_patient_owner': is_patient_owner,
        'is_doctor_owner': is_doctor_owner,
    }
    return render(request, 'appointments/detail.html', context)


@login_required
def cancel_appointment(request, pk):
    """Cancel an appointment."""
    appointment = get_object_or_404(Appointment, pk=pk)

    can_cancel = (request.user == appointment.patient or
                  (hasattr(request.user, 'doctor_profile') and
                   request.user.doctor_profile == appointment.doctor))

    if not can_cancel:
        messages.error(request, 'Access denied.')
        return redirect('accounts:home')

    if appointment.status in ('completed', 'cancelled'):
        messages.warning(request, 'This appointment cannot be cancelled.')
        return redirect('appointments:detail', pk=pk)

    if request.method == 'POST':
        appointment.status = 'cancelled'
        appointment.save()
        messages.success(request, 'Appointment cancelled successfully.')
        if request.user.is_patient:
            return redirect('appointments:my_appointments')
        return redirect('appointments:doctor_appointments')

    return render(request, 'appointments/cancel_confirm.html', {'appointment': appointment})
