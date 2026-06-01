from django.contrib import admin
from .models import Symptom, Disease, SymptomDisease


class SymptomDiseaseInline(admin.TabularInline):
    model = SymptomDisease
    extra = 1


@admin.register(Symptom)
class SymptomAdmin(admin.ModelAdmin):
    list_display = ('name', 'body_part', 'is_active')
    list_filter = ('body_part', 'is_active')
    list_editable = ('is_active',)
    search_fields = ('name',)
    inlines = [SymptomDiseaseInline]


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ('name', 'recommended_specialty', 'severity', 'is_emergency')
    list_filter = ('severity', 'is_emergency', 'recommended_specialty')
    list_editable = ('severity', 'is_emergency')
    search_fields = ('name',)
    inlines = [SymptomDiseaseInline]


@admin.register(SymptomDisease)
class SymptomDiseaseAdmin(admin.ModelAdmin):
    list_display = ('symptom', 'disease', 'weight')
    list_filter = ('disease',)
