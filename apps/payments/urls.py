from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('<int:appointment_pk>/pay/', views.payment_page, name='pay'),
    path('<int:appointment_pk>/process/', views.process_payment, name='process'),
    path('receipt/<int:pk>/', views.receipt, name='receipt'),
    path('history/', views.payment_history, name='history'),
]
