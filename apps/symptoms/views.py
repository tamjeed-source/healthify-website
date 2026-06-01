"""
Healthify — Symptoms Views
Rule-based symptom checker algorithm
"""

from django.shortcuts import render
from .models import Symptom, Disease, SymptomDisease
from apps.doctors.models import DoctorProfile


def symptom_checker(request):
    """Display the symptom checker form grouped by body part."""
    symptoms = Symptom.objects.filter(is_active=True).order_by('body_part', 'name')

    # Group by body part
    grouped = {}
    for s in symptoms:
        label = s.get_body_part_display()
        grouped.setdefault(label, []).append(s)

    return render(request, 'symptoms/checker.html', {'grouped_symptoms': grouped})


def symptom_result(request):
    """Process selected symptoms and return matched diseases with doctor suggestions."""
    if request.method != 'POST':
        from django.shortcuts import redirect
        return redirect('symptoms:checker')

    selected_ids = request.POST.getlist('symptoms')

    if not selected_ids:
        from django.contrib import messages
        messages.warning(request, 'Please select at least one symptom.')
        from django.shortcuts import redirect
        return redirect('symptoms:checker')

    selected_symptoms = Symptom.objects.filter(id__in=selected_ids)

    # ---- Scoring Algorithm ----
    # For each disease, sum up the weights of matching symptoms
    disease_scores = {}
    links = SymptomDisease.objects.filter(
        symptom__in=selected_symptoms
    ).select_related('disease', 'disease__recommended_specialty')

    for link in links:
        d = link.disease
        disease_scores[d] = disease_scores.get(d, 0) + link.weight

    if not disease_scores:
        results = []
    else:
        # Sort by score descending, take top 5
        sorted_diseases = sorted(disease_scores.items(), key=lambda x: x[1], reverse=True)[:5]

        results = []
        max_score = sorted_diseases[0][1] if sorted_diseases else 1

        for disease, score in sorted_diseases:
            match_pct = min(int((score / max_score) * 100), 99)
            # Find available doctors for this specialty
            doctors = []
            if disease.recommended_specialty:
                doctors = DoctorProfile.objects.filter(
                    specialty=disease.recommended_specialty,
                    verification_status='verified'
                )[:3]

            results.append({
                'disease': disease,
                'score': score,
                'match_pct': match_pct,
                'doctors': doctors,
            })

    context = {
        'selected_symptoms': selected_symptoms,
        'results': results,
        'symptom_count': selected_symptoms.count(),
    }
    return render(request, 'symptoms/result.html', context)
