"""
Healthify — Reports App Models
Medical report upload and management system
"""

from django.db import models
from apps.accounts.models import CustomUser
from apps.appointments.models import Appointment


def report_upload_path(instance, filename):
    """Upload reports to: media/reports/patient_<id>/<filename>"""
    return f'reports/patient_{instance.patient.id}/{filename}'


class MedicalReport(models.Model):
    """A medical report uploaded by doctor after appointment."""

    REPORT_TYPES = [
        ('prescription',  'Prescription'),
        ('lab_result',    'Lab Result'),
        ('xray',          'X-Ray / Scan'),
        ('diagnosis',     'Diagnosis Report'),
        ('other',         'Other'),
    ]

    patient     = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE,
        related_name='medical_reports', limit_choices_to={'user_type': 'patient'}
    )
    doctor      = models.ForeignKey(
        CustomUser, on_delete=models.SET_NULL, null=True,
        related_name='uploaded_reports', limit_choices_to={'user_type': 'doctor'}
    )
    appointment = models.ForeignKey(
        Appointment, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='reports'
    )
    report_type  = models.CharField(max_length=15, choices=REPORT_TYPES, default='diagnosis')
    title        = models.CharField(max_length=200)
    description  = models.TextField(blank=True)
    report_file  = models.FileField(upload_to=report_upload_path)
    is_visible_to_patient = models.BooleanField(default=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    @property
    def file_extension(self):
        name = self.report_file.name
        return name.split('.')[-1].upper() if '.' in name else 'FILE'

    @property
    def file_icon(self):
        ext = self.file_extension.lower()
        if ext == 'pdf':   return '📄'
        if ext in ('jpg','jpeg','png','webp'): return '🖼️'
        if ext in ('doc','docx'): return '📝'
        return '📎'

    def __str__(self):
        return f"{self.title} — {self.patient.username}"

    class Meta:
        ordering = ['-created_at']
