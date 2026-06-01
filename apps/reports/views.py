"""
Healthify — Reports Views
Upload, list, view and delete medical reports
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import MedicalReport
from .forms import UploadReportForm


@login_required
def my_reports(request):
    """Patient views their own reports."""
    if request.user.is_doctor:
        return redirect('reports:doctor_reports')

    reports = MedicalReport.objects.filter(
        patient=request.user,
        is_visible_to_patient=True
    ).select_related('doctor', 'appointment')

    type_filter = request.GET.get('type', '')
    if type_filter:
        reports = reports.filter(report_type=type_filter)

    context = {
        'reports': reports,
        'type_filter': type_filter,
        'report_types': MedicalReport.REPORT_TYPES,
        'total': reports.count(),
    }
    return render(request, 'reports/my_reports.html', context)


@login_required
def doctor_reports(request):
    """Doctor views all reports they uploaded."""
    if not request.user.is_doctor:
        return redirect('reports:my_reports')

    reports = MedicalReport.objects.filter(
        doctor=request.user
    ).select_related('patient', 'appointment')

    type_filter = request.GET.get('type', '')
    if type_filter:
        reports = reports.filter(report_type=type_filter)

    context = {
        'reports': reports,
        'type_filter': type_filter,
        'report_types': MedicalReport.REPORT_TYPES,
    }
    return render(request, 'reports/doctor_reports.html', context)


@login_required
def upload_report(request):
    """Doctor uploads a new medical report for a patient."""
    if not request.user.is_doctor:
        messages.error(request, 'Only doctors can upload reports.')
        return redirect('accounts:home')

    if request.method == 'POST':
        form = UploadReportForm(request.POST, request.FILES, doctor=request.user)
        if form.is_valid():
            report = form.save(commit=False)
            report.doctor = request.user

            # Auto-link patient from appointment if selected
            appointment = form.cleaned_data.get('appointment')
            if appointment:
                report.patient = appointment.patient
            else:
                # Manual patient selection from POST
                from apps.accounts.models import CustomUser
                patient_id = request.POST.get('patient_id')
                if patient_id:
                    try:
                        report.patient = CustomUser.objects.get(pk=patient_id, user_type='patient')
                    except CustomUser.DoesNotExist:
                        messages.error(request, 'Patient not found.')
                        return render(request, 'reports/upload.html', {'form': form})
                else:
                    messages.error(request, 'Please select an appointment or patient.')
                    return render(request, 'reports/upload.html', {'form': form})

            report.save()
            messages.success(request, f'Report "{report.title}" uploaded successfully!')
            return redirect('reports:doctor_reports')
    else:
        form = UploadReportForm(doctor=request.user)

    # Get doctor's patients for manual selection
    from apps.appointments.models import Appointment
    try:
        doctor_profile = request.user.doctor_profile
        patients = Appointment.objects.filter(
            doctor=doctor_profile
        ).values_list('patient', flat=True).distinct()
        from apps.accounts.models import CustomUser
        patient_list = CustomUser.objects.filter(pk__in=patients)
    except Exception:
        patient_list = []

    context = {'form': form, 'patient_list': patient_list}
    return render(request, 'reports/upload.html', context)


@login_required
def report_detail(request, pk):
    """View a single report."""
    report = get_object_or_404(MedicalReport, pk=pk)

    # Access control
    is_owner = (request.user == report.patient)
    is_uploader = (request.user == report.doctor)

    if not (is_owner or is_uploader or request.user.is_staff):
        messages.error(request, 'Access denied.')
        return redirect('accounts:home')

    if is_owner and not report.is_visible_to_patient:
        messages.error(request, 'This report is not available.')
        return redirect('reports:my_reports')

    return render(request, 'reports/detail.html', {
        'report': report,
        'is_uploader': is_uploader,
    })


@login_required
def delete_report(request, pk):
    """Doctor deletes a report."""
    report = get_object_or_404(MedicalReport, pk=pk, doctor=request.user)

    if request.method == 'POST':
        title = report.title
        report.report_file.delete(save=False)
        report.delete()
        messages.success(request, f'Report "{title}" deleted.')
        return redirect('reports:doctor_reports')

    return render(request, 'reports/delete_confirm.html', {'report': report})
