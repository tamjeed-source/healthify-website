from django import forms
from .models import Appointment


class AppointmentBookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ('appointment_date', 'appointment_time', 'reason')
        widgets = {
            'appointment_date': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date', 'id': 'id_appt_date'
            }),
            'appointment_time': forms.TimeInput(attrs={
                'class': 'form-control', 'type': 'time', 'id': 'id_appt_time'
            }),
            'reason': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Describe your symptoms or reason for visit...',
                'id': 'id_appt_reason'
            }),
        }

    def clean_appointment_date(self):
        from django.utils import timezone
        date = self.cleaned_data.get('appointment_date')
        if date and date < timezone.localdate():
            raise forms.ValidationError('Appointment date cannot be in the past.')
        return date


class DoctorNotesForm(forms.ModelForm):
    """Doctor adds notes and updates status after appointment."""
    class Meta:
        model = Appointment
        fields = ('status', 'notes')
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control', 'id': 'id_status'}),
            'notes': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': 'Add diagnosis notes, prescriptions, etc.',
                'id': 'id_notes'
            }),
        }
