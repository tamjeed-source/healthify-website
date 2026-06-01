from django.contrib import admin
from .models import MedicalReport


@admin.register(MedicalReport)
class MedicalReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'patient', 'doctor', 'report_type', 'is_visible_to_patient', 'created_at')
    list_filter = ('report_type', 'is_visible_to_patient', 'created_at')
    list_editable = ('is_visible_to_patient',)
    search_fields = ('title', 'patient__username', 'doctor__username')
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at',)
