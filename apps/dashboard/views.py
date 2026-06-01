"""
Healthify — Dashboard Views (Phase 8)
Custom Admin Panel: Home | Users | Doctors | Appointments | Payments | Analytics
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Sum, Q

from apps.accounts.models import CustomUser
from apps.appointments.models import Appointment
from apps.payments.models import PaymentTransaction
from apps.doctors.models import DoctorProfile


def admin_required(view_func):
    """Decorator: only admin/staff can access."""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not (request.user.is_admin_user or request.user.is_staff):
            messages.error(request, 'Admin access required.')
            return redirect('accounts:home')
        return view_func(request, *args, **kwargs)
    return wrapper


# ── Helper: pending doctors count for sidebar badge ──
def _base_ctx():
    return {
        'pending_doctors': CustomUser.objects.filter(
            user_type='doctor', is_verified=False).count()
    }


# ─────────────────────────────────────────────────────────────
#  1. ADMIN HOME
# ─────────────────────────────────────────────────────────────
@login_required
@admin_required
def admin_home(request):
    today = timezone.localdate()
    ctx = _base_ctx()
    ctx.update({
        'total_patients':  CustomUser.objects.filter(user_type='patient').count(),
        'total_doctors':   CustomUser.objects.filter(user_type='doctor').count(),
        'total_appts':     Appointment.objects.count(),
        'today_appts':     Appointment.objects.filter(appointment_date=today).count(),
        'total_revenue':   PaymentTransaction.objects.filter(
            status='success').aggregate(t=Sum('amount'))['t'] or 0,
        'recent_appts':    Appointment.objects.select_related(
            'patient', 'doctor', 'doctor__user').order_by('-created_at')[:8],
        'recent_payments': PaymentTransaction.objects.select_related(
            'patient', 'appointment__doctor').order_by('-created_at')[:5],
        'unverified':      CustomUser.objects.filter(
            user_type='doctor', is_verified=False).order_by('-date_joined')[:4],
    })
    return render(request, 'dashboard/admin_home.html', ctx)


# ─────────────────────────────────────────────────────────────
#  2. USER MANAGEMENT
# ─────────────────────────────────────────────────────────────
@login_required
@admin_required
def admin_users(request):
    q    = request.GET.get('q', '')
    role = request.GET.get('role', '')
    users = CustomUser.objects.all()
    if q:
        users = users.filter(Q(username__icontains=q) | Q(first_name__icontains=q)
                             | Q(last_name__icontains=q) | Q(email__icontains=q))
    if role:
        users = users.filter(user_type=role)
    ctx = _base_ctx()
    ctx.update({'users': users.order_by('-date_joined'), 'q': q, 'role': role})
    return render(request, 'dashboard/admin_users.html', ctx)


@login_required
@admin_required
def admin_toggle_user(request, pk):
    """Activate / Deactivate a user."""
    if request.method == 'POST':
        user = get_object_or_404(CustomUser, pk=pk)
        if user == request.user:
            messages.error(request, "You cannot deactivate yourself.")
        else:
            user.is_active = not user.is_active
            user.save(update_fields=['is_active'])
            action = 'activated' if user.is_active else 'deactivated'
            messages.success(request, f"User {user.full_name} has been {action}.")
    return redirect('dashboard:admin_users')


# ─────────────────────────────────────────────────────────────
#  3. DOCTOR VERIFICATION
# ─────────────────────────────────────────────────────────────
@login_required
@admin_required
def admin_doctors(request):
    doctors = CustomUser.objects.filter(user_type='doctor').order_by('is_verified', '-date_joined')
    ctx = _base_ctx()
    ctx.update({'doctors': doctors})
    return render(request, 'dashboard/admin_doctors.html', ctx)


@login_required
@admin_required
def admin_verify_doctor(request, pk):
    """Verify or reject a doctor."""
    if request.method == 'POST':
        action = request.POST.get('action')
        user = get_object_or_404(CustomUser, pk=pk, user_type='doctor')
        if action == 'verify':
            user.is_verified = True
            user.save(update_fields=['is_verified'])
            messages.success(request, f"Dr. {user.full_name} has been verified.")
        elif action == 'reject':
            user.is_verified = False
            user.save(update_fields=['is_verified'])
            messages.warning(request, f"Dr. {user.full_name} verification rejected.")
    return redirect('dashboard:admin_doctors')


# ─────────────────────────────────────────────────────────────
#  4. APPOINTMENTS
# ─────────────────────────────────────────────────────────────
@login_required
@admin_required
def admin_appointments(request):
    status = request.GET.get('status', '')
    q      = request.GET.get('q', '')
    appts  = Appointment.objects.select_related('patient', 'doctor', 'doctor__user')
    if status:
        appts = appts.filter(status=status)
    if q:
        appts = appts.filter(
            Q(patient__first_name__icontains=q) | Q(patient__last_name__icontains=q)
            | Q(doctor__user__first_name__icontains=q))
    ctx = _base_ctx()
    ctx.update({'appts': appts.order_by('-appointment_date', '-appointment_time'),
                'status': status, 'q': q})
    return render(request, 'dashboard/admin_appointments.html', ctx)


# ─────────────────────────────────────────────────────────────
#  5. PAYMENTS
# ─────────────────────────────────────────────────────────────
@login_required
@admin_required
def admin_payments(request):
    method = request.GET.get('method', '')
    txns   = PaymentTransaction.objects.select_related('patient', 'appointment__doctor')
    if method:
        txns = txns.filter(method=method)
    total_rev = txns.filter(status='success').aggregate(t=Sum('amount'))['t'] or 0
    ctx = _base_ctx()
    ctx.update({'txns': txns.order_by('-created_at'), 'method': method, 'total_rev': total_rev})
    return render(request, 'dashboard/admin_payments.html', ctx)


# ─────────────────────────────────────────────────────────────
#  6. ANALYTICS
# ─────────────────────────────────────────────────────────────
@login_required
@admin_required
def admin_analytics(request):
    # Appointments by status
    appt_stats = Appointment.objects.values('status').annotate(count=Count('id'))
    appt_labels  = [a['status'].capitalize() for a in appt_stats]
    appt_counts  = [a['count'] for a in appt_stats]

    # Payments by method
    pay_stats   = PaymentTransaction.objects.filter(
        status='success').values('method').annotate(total=Sum('amount'))
    pay_labels  = [p['method'].capitalize() for p in pay_stats]
    pay_totals  = [float(p['total']) for p in pay_stats]

    # User distribution
    user_roles  = ['Patients', 'Doctors', 'Admins']
    user_counts = [
        CustomUser.objects.filter(user_type='patient').count(),
        CustomUser.objects.filter(user_type='doctor').count(),
        CustomUser.objects.filter(user_type='admin').count(),
    ]

    ctx = _base_ctx()
    ctx.update({
        'appt_labels': appt_labels,
        'appt_counts': appt_counts,
        'pay_labels':  pay_labels,
        'pay_totals':  pay_totals,
        'user_roles':  user_roles,
        'user_counts': user_counts,
        'total_revenue': PaymentTransaction.objects.filter(
            status='success').aggregate(t=Sum('amount'))['t'] or 0,
        'total_appts':  Appointment.objects.count(),
        'total_users':  CustomUser.objects.count(),
    })
    return render(request, 'dashboard/admin_analytics.html', ctx)


# ─────────────────────────────────────────────────────────────
#  DOCTOR & PATIENT DASHBOARDS (unchanged)
# ─────────────────────────────────────────────────────────────
@login_required
def doctor_home(request):
    if not request.user.is_doctor:
        return redirect('accounts:dashboard_redirect')
    try:
        profile = request.user.doctor_profile
    except Exception:
        profile = None
    today = timezone.localdate()
    all_appts = Appointment.objects.filter(
        doctor=profile).select_related('patient') if profile else Appointment.objects.none()
    upcoming = all_appts.filter(
        appointment_date__gte=today,
        status__in=['pending', 'confirmed']
    ).order_by('appointment_date', 'appointment_time')[:6]
    revenue = PaymentTransaction.objects.filter(
        appointment__doctor=profile, status='success'
    ).aggregate(t=Sum('amount'))['t'] or 0 if profile else 0
    return render(request, 'dashboard/doctor_home.html', {
        'profile': profile,
        'upcoming': upcoming,
        'total_appts': all_appts.count(),
        'pending_count': all_appts.filter(status='pending').count(),
        'total_patients': all_appts.values('patient').distinct().count(),
        'completed': all_appts.filter(status='completed').count(),
        'revenue': revenue,
    })


@login_required
def patient_home(request):
    if not request.user.is_patient:
        return redirect('accounts:dashboard_redirect')
    today = timezone.localdate()
    appointments = Appointment.objects.filter(
        patient=request.user).select_related('doctor', 'doctor__user')
    upcoming = appointments.filter(
        appointment_date__gte=today,
        status__in=['pending', 'confirmed']
    ).order_by('appointment_date', 'appointment_time')[:5]
    past = appointments.filter(appointment_date__lt=today).order_by('-appointment_date')[:5]
    payments = PaymentTransaction.objects.filter(
        patient=request.user).select_related('appointment__doctor').order_by('-created_at')[:5]
    total_spent = PaymentTransaction.objects.filter(
        patient=request.user, status='success'
    ).aggregate(t=Sum('amount'))['t'] or 0
    return render(request, 'dashboard/patient_home.html', {
        'upcoming': upcoming,
        'past': past,
        'payments': payments,
        'total_appts': appointments.count(),
        'total_spent': total_spent,
        'doctors_visited': appointments.values('doctor').distinct().count(),
        'unpaid_count': appointments.filter(payment_status='unpaid').count(),
    })
