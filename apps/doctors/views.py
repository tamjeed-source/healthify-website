"""
Healthify — Doctors Views
List, Detail, Doctor Dashboard, Profile Setup
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Value
from django.db.models.functions import Concat
from .models import DoctorProfile, Specialty, DoctorAvailability
from .forms import DoctorProfileForm, DoctorAvailabilityForm, DoctorReviewForm


def doctor_list(request):
    """Public doctor listing with search and filters."""
    doctors = DoctorProfile.objects.filter(
        verification_status='verified'
    ).select_related('user', 'specialty')

    # Annotate full name at DB level for combined search (e.g. "Ghani Khan")
    doctors = doctors.annotate(
        full_name_search=Concat(
            'user__first_name', Value(' '), 'user__last_name'
        )
    )

    # Search
    query = request.GET.get('q', '').strip()
    if query:
        doctors = doctors.filter(
            Q(full_name_search__icontains=query)  |
            Q(user__first_name__icontains=query)   |
            Q(user__last_name__icontains=query)    |
            Q(specialty__name__icontains=query)    |
            Q(qualification__icontains=query)      |
            Q(clinic_name__icontains=query)
        )

    # Filter by specialty
    specialty_id = request.GET.get('specialty', '')
    if specialty_id:
        doctors = doctors.filter(specialty_id=specialty_id)

    # Filter by availability
    available_today = request.GET.get('available', '')
    if available_today:
        doctors = doctors.filter(is_available_today=True)

    # Filter by max fee
    max_fee = request.GET.get('max_fee', '')
    if max_fee:
        try:
            doctors = doctors.filter(consultation_fee__lte=float(max_fee))
        except ValueError:
            pass

    specialties = Specialty.objects.filter(is_active=True)

    context = {
        'doctors': doctors,
        'specialties': specialties,
        'query': query,
        'selected_specialty': specialty_id,
        'available_today': available_today,
        'max_fee': max_fee,
        'total_count': doctors.count(),
    }
    return render(request, 'doctors/list.html', context)


def doctor_detail(request, pk):
    """Public doctor profile page."""
    doctor = get_object_or_404(
        DoctorProfile,
        pk=pk,
        verification_status='verified'
    )
    availability = doctor.availability.filter(is_available=True).order_by('day_of_week')
    reviews = doctor.reviews.all()[:5]
    user_has_reviewed = False

    review_form = None
    if request.user.is_authenticated and request.user.is_patient:
        from .models import DoctorReview
        user_has_reviewed = DoctorReview.objects.filter(
            doctor=doctor, patient=request.user
        ).exists()

        if request.method == 'POST' and not user_has_reviewed:
            review_form = DoctorReviewForm(request.POST)
            if review_form.is_valid():
                review = review_form.save(commit=False)
                review.doctor = doctor
                review.patient = request.user
                review.save()
                messages.success(request, 'Your review has been submitted!')
                return redirect('doctors:detail', pk=pk)
        else:
            review_form = DoctorReviewForm()

    context = {
        'doctor': doctor,
        'availability': availability,
        'reviews': reviews,
        'review_form': review_form,
        'user_has_reviewed': user_has_reviewed,
    }
    return render(request, 'doctors/detail.html', context)


@login_required
def doctor_dashboard(request):
    """Doctor's personal dashboard — profile + availability setup."""
    if not request.user.is_doctor:
        messages.error(request, 'Access denied.')
        return redirect('accounts:home')

    # Get or create doctor profile
    profile, created = DoctorProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = DoctorProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('doctors:dashboard')
    else:
        form = DoctorProfileForm(instance=profile)

    availability = DoctorAvailability.objects.filter(doctor=profile)

    context = {
        'profile': profile,
        'form': form,
        'availability': availability,
    }
    return render(request, 'doctors/dashboard.html', context)


@login_required
def save_availability(request):
    """Save a single availability slot for doctor."""
    if not request.user.is_doctor:
        return redirect('accounts:home')

    profile = get_object_or_404(DoctorProfile, user=request.user)

    if request.method == 'POST':
        form = DoctorAvailabilityForm(request.POST)
        if form.is_valid():
            day = form.cleaned_data['day_of_week']
            # Update or create for that day
            avail, _ = DoctorAvailability.objects.update_or_create(
                doctor=profile,
                day_of_week=day,
                defaults={
                    'start_time': form.cleaned_data['start_time'],
                    'end_time': form.cleaned_data['end_time'],
                    'is_available': form.cleaned_data['is_available'],
                    'max_appointments': form.cleaned_data['max_appointments'],
                }
            )
            messages.success(request, f'Availability for {avail.get_day_of_week_display()} saved!')
        else:
            messages.error(request, 'Invalid data. Please check the form.')

    return redirect('doctors:dashboard')
