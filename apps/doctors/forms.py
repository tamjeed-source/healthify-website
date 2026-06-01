from django import forms
from .models import DoctorProfile, DoctorAvailability, DoctorReview


class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = DoctorProfile
        fields = ('specialty', 'qualification', 'experience_years',
                  'consultation_fee', 'bio', 'clinic_name', 'clinic_address', 'is_available_today')
        widgets = {
            'specialty': forms.Select(attrs={'class': 'form-control', 'id': 'id_specialty'}),
            'qualification': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. MBBS, FCPS', 'id': 'id_qualification'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'id': 'id_exp'}),
            'consultation_fee': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'id': 'id_fee'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Write a short intro about yourself...', 'id': 'id_bio'}),
            'clinic_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Clinic / Hospital name', 'id': 'id_clinic_name'}),
            'clinic_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full clinic address in Kharian', 'id': 'id_clinic_address'}),
            'is_available_today': forms.CheckboxInput(attrs={'class': 'form-check-input', 'id': 'id_available_today'}),
        }


class DoctorAvailabilityForm(forms.ModelForm):
    class Meta:
        model = DoctorAvailability
        fields = ('day_of_week', 'start_time', 'end_time', 'is_available', 'max_appointments')
        widgets = {
            'day_of_week': forms.Select(attrs={'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'max_appointments': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
        }


class DoctorReviewForm(forms.ModelForm):
    class Meta:
        model = DoctorReview
        fields = ('rating', 'comment')
        widgets = {
            'rating': forms.HiddenInput(attrs={'id': 'id_rating_value'}),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Share your experience with this doctor...',
                'id': 'id_review_comment'
            }),
        }
