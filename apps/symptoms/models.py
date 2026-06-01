"""
Healthify — Symptoms App Models
Rule-based symptom checker: Symptom → Disease → Specialty
"""

from django.db import models
from apps.doctors.models import Specialty


class Disease(models.Model):
    """A disease/condition that can be diagnosed."""
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    recommended_specialty = models.ForeignKey(
        Specialty, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='diseases'
    )
    severity = models.CharField(
        max_length=10,
        choices=[('mild','Mild'), ('moderate','Moderate'), ('severe','Severe')],
        default='moderate'
    )
    first_aid_tips = models.TextField(
        blank=True,
        help_text='Immediate steps patient can take'
    )
    is_emergency = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Symptom(models.Model):
    """A single medical symptom."""
    name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)
    body_part = models.CharField(
        max_length=50,
        choices=[
            ('head','Head'), ('chest','Chest'), ('abdomen','Abdomen'),
            ('skin','Skin'), ('limbs','Limbs'), ('general','General'),
            ('throat','Throat'), ('eyes','Eyes'),
        ],
        default='general'
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['body_part', 'name']


class SymptomDisease(models.Model):
    """Many-to-many link between symptoms and diseases with weight score."""
    symptom = models.ForeignKey(Symptom, on_delete=models.CASCADE, related_name='disease_links')
    disease = models.ForeignKey(Disease, on_delete=models.CASCADE, related_name='symptom_links')
    weight = models.FloatField(
        default=1.0,
        help_text='How strongly this symptom indicates this disease (0.1–1.0)'
    )

    def __str__(self):
        return f"{self.symptom} → {self.disease} ({self.weight})"

    class Meta:
        unique_together = ['symptom', 'disease']
