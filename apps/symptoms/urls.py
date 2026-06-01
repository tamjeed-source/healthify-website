from django.urls import path
from . import views

app_name = 'symptoms'

urlpatterns = [
    path('checker/', views.symptom_checker, name='checker'),
    path('result/', views.symptom_result, name='result'),
]
