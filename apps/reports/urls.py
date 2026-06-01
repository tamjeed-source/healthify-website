from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.my_reports, name='my_reports'),
    path('doctor/', views.doctor_reports, name='doctor_reports'),
    path('upload/', views.upload_report, name='upload'),
    path('<int:pk>/', views.report_detail, name='detail'),
    path('<int:pk>/delete/', views.delete_report, name='delete'),
]
