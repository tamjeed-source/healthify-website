from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # ── Admin Panel ──
    path('admin/',                    views.admin_home,         name='admin_home'),
    path('admin/users/',              views.admin_users,        name='admin_users'),
    path('admin/users/<int:pk>/toggle/', views.admin_toggle_user, name='admin_toggle_user'),
    path('admin/doctors/',            views.admin_doctors,      name='admin_doctors'),
    path('admin/doctors/<int:pk>/verify/', views.admin_verify_doctor, name='admin_verify_doctor'),
    path('admin/appointments/',       views.admin_appointments, name='admin_appointments'),
    path('admin/payments/',           views.admin_payments,     name='admin_payments'),
    path('admin/analytics/',          views.admin_analytics,    name='admin_analytics'),

    # ── Role Dashboards ──
    path('doctor/',  views.doctor_home,  name='doctor_home'),
    path('patient/', views.patient_home, name='patient_home'),
]
