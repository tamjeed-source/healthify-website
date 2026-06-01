"""
Healthify — Accounts Forms
Registration, Login, and Profile Update forms
"""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import CustomUser


class PatientRegistrationForm(UserCreationForm):
    """Registration form for Patients."""

    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your first name',
            'id': 'id_first_name',
        })
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your last name',
            'id': 'id_last_name',
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'id': 'id_email',
        })
    )
    phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. 0300-1234567',
            'id': 'id_phone',
        })
    )
    gender = forms.ChoiceField(
        choices=[('', 'Select Gender'), ('male', 'Male'), ('female', 'Female'), ('other', 'Other')],
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'id_gender',
        })
    )
    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'id': 'id_dob',
        })
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email',
                  'phone', 'gender', 'date_of_birth', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Choose a username',
                'id': 'id_username',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Create a strong password',
            'id': 'id_password1',
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm your password',
            'id': 'id_password2',
        })
        # Remove help texts for cleaner UI
        for field in self.fields.values():
            field.help_text = None

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = 'patient'
        user.email = self.cleaned_data.get('email')
        user.phone = self.cleaned_data.get('phone')
        user.gender = self.cleaned_data.get('gender')
        user.date_of_birth = self.cleaned_data.get('date_of_birth')
        if commit:
            user.save()
        return user


class DoctorRegistrationForm(UserCreationForm):
    """Registration form for Doctors."""

    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your first name',
            'id': 'id_doc_first_name',
        })
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your last name',
            'id': 'id_doc_last_name',
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your professional email',
            'id': 'id_doc_email',
        })
    )
    phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. 0300-1234567',
            'id': 'id_doc_phone',
        })
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email', 'phone', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Choose a username',
                'id': 'id_doc_username',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Create a strong password',
            'id': 'id_doc_password1',
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm your password',
            'id': 'id_doc_password2',
        })
        for field in self.fields.values():
            field.help_text = None

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = 'doctor'
        user.email = self.cleaned_data.get('email')
        user.phone = self.cleaned_data.get('phone')
        user.is_verified = False  # Needs admin verification
        if commit:
            user.save()
        return user


class HealthifyLoginForm(AuthenticationForm):
    """Custom styled login form."""

    username = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email',
            'id': 'id_login_email',
            'autofocus': True,
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'id': 'id_login_password',
        })
        for field in self.fields.values():
            field.help_text = None


class ProfileUpdateForm(forms.ModelForm):
    """Form for updating user profile."""

    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email', 'phone',
                  'gender', 'date_of_birth', 'city', 'profile_picture')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'id': 'id_pf_first_name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'id': 'id_pf_last_name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'id': 'id_pf_email'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '0300-1234567', 'id': 'id_pf_phone'}),
            'gender': forms.Select(
                choices=[('', 'Select Gender'), ('male', 'Male'), ('female', 'Female'), ('other', 'Other')],
                attrs={'class': 'form-control', 'id': 'id_pf_gender'}
            ),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'id': 'id_pf_dob'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'id': 'id_pf_city'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control', 'id': 'id_pf_picture', 'accept': 'image/*'}),
        }
