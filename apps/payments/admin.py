from django.contrib import admin
from .models import PaymentTransaction


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display  = ('transaction_ref', 'patient', 'appointment', 'amount', 'method', 'status', 'paid_at')
    list_filter   = ('status', 'method', 'created_at')
    search_fields = ('patient__username', 'card_last4')
    readonly_fields = ('transaction_id', 'transaction_ref', 'created_at', 'paid_at')
    date_hierarchy = 'created_at'
