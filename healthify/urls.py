"""
Healthify — Main URL Configuration
All app URLs are included here.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django Admin Panel
    path('admin/', admin.site.urls),

    # Home page (will be handled by accounts app)
    path('', include('apps.accounts.urls', namespace='accounts')),

    # Doctor app URLs
    path('doctors/', include('apps.doctors.urls', namespace='doctors')),

    # Appointment app URLs
    path('appointments/', include('apps.appointments.urls', namespace='appointments')),

    # Symptom checker URLs
    path('symptoms/', include('apps.symptoms.urls', namespace='symptoms')),

    # Payment URLs
    path('payments/', include('apps.payments.urls', namespace='payments')),

    # Medical Reports URLs
    path('reports/', include('apps.reports.urls', namespace='reports')),

    # Admin Dashboard URLs
    path('dashboard/', include('apps.dashboard.urls', namespace='dashboard')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
