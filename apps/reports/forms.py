from django import forms
from .models import MedicalReport


class UploadReportForm(forms.ModelForm):
    class Meta:
        model = MedicalReport
        fields = ('report_type', 'title', 'description', 'report_file',
                  'appointment', 'is_visible_to_patient')
        widgets = {
            'report_type': forms.Select(attrs={'class': 'form-control', 'id': 'id_report_type'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Blood Test Report', 'id': 'id_report_title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Additional notes or diagnosis summary...', 'id': 'id_report_desc'}),
            'report_file': forms.FileInput(attrs={'class': 'form-control', 'id': 'id_report_file', 'accept': '.pdf,.jpg,.jpeg,.png,.doc,.docx'}),
            'appointment': forms.Select(attrs={'class': 'form-control', 'id': 'id_report_appt'}),
            'is_visible_to_patient': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_report_visible'}),
        }

    def __init__(self, *args, doctor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['appointment'].required = False
        self.fields['description'].required = False
        if doctor:
            from apps.appointments.models import Appointment
            self.fields['appointment'].queryset = Appointment.objects.filter(
                doctor__user=doctor
            ).order_by('-appointment_date')
        else:
            from apps.appointments.models import Appointment
            self.fields['appointment'].queryset = Appointment.objects.none()
