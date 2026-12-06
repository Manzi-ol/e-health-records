from datetime import date

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from .models import Clinician, Patient, Prescription, Visit


def opts(items, selected=None):
    return [{"value": str(i.pk), "label": str(i), "selected": str(i.pk) == str(selected or "")} for i in items]


def form_page(request, title, fields, save, cancel):
    if request.method == "POST":
        data = {f["name"]: request.POST.get(f["name"], "").strip() for f in fields}
        try:
            return redirect(save(data))
        except (ValidationError, ValueError, IntegrityError) as exc:
            if hasattr(exc, "messages"):
                message = exc.messages[0]
            elif "UNIQUE constraint failed" in str(exc):
                message = "That record already exists."
            else:
                message = str(exc) or "Please check the form."
            messages.error(request, message)
            for field in fields:
                if field["name"] in data:
                    field["value"] = data[field["name"]]
    return render(request, "form.html", {"title": title, "fields": fields, "cancel": cancel})


def table(request, title, columns, rows, add_url=None, subtitle=""):
    return render(request, "list.html", {"title": title, "columns": columns, "rows": rows,
                                         "add_url": add_url, "subtitle": subtitle})


def home(request):
    return render(request, "index.html", {
        "patients": Patient.objects.count(), "clinicians": Clinician.objects.count(),
        "visits": Visit.objects.count(), "prescriptions": Prescription.objects.count(),
        "today": date.today(), "recent": Visit.objects.select_related("patient", "clinician")[:6],
    })


def patients(request):
    rows = [{"cells": [p.name, p.blood_type or "-", p.district or "-", p.visits.count()],
             "actions": [{"label": "Profile", "url": "/patients/%s/" % p.pk}]}
            for p in Patient.objects.order_by("name")]
    return table(request, "Patients", ["Name", "Blood type", "District", "Visits"], rows, "/patients/new/",
                 "Everyone with a record at the clinic.")


def patient_new(request):
    fields = [
        {"name": "name", "label": "Full name", "required": True},
        {"name": "dob", "label": "Date of birth", "type": "date"},
        {"name": "phone", "label": "Phone"},
        {"name": "blood_type", "label": "Blood type", "type": "select", "options": [
            {"value": v, "label": l, "selected": v == "O+"} for v, l in Patient.BLOOD]},
        {"name": "district", "label": "District"},
    ]

    def save(data):
        patient = Patient(name=data["name"], dob=data["dob"] or None, phone=data["phone"],
                          blood_type=data["blood_type"], district=data["district"])
        patient.full_clean()
        patient.save()
        return "/patients/%s/" % patient.pk
    return form_page(request, "New patient", fields, save, "/patients/")


def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    return render(request, "detail.html", {"patient": patient,
                                           "visits": patient.visits.select_related("clinician")})


def clinicians(request):
    rows = [{"cells": [c.name, c.specialty, c.email]} for c in Clinician.objects.order_by("name")]
    return table(request, "Clinicians", ["Name", "Specialty", "Email"], rows, "/clinicians/new/",
                 "Clinical staff available for visits.")


def clinician_new(request):
    fields = [
        {"name": "name", "label": "Full name", "required": True},
        {"name": "specialty", "label": "Specialty", "required": True},
        {"name": "email", "label": "Email", "type": "email", "required": True},
    ]

    def save(data):
        clinician = Clinician(**data)
        clinician.full_clean()
        clinician.save()
        return "/clinicians/"
    return form_page(request, "New clinician", fields, save, "/clinicians/")


def visits(request):
    rows = [{"cells": [v.date, v.patient.name, v.clinician.name, v.reason, v.diagnosis or "-"]}
            for v in Visit.objects.select_related("patient", "clinician")]
    return table(request, "Visits", ["Date", "Patient", "Clinician", "Reason", "Diagnosis"], rows,
                 "/visits/new/", "Every consultation, newest first.")


def visit_new(request):
    fields = [
        {"name": "patient", "label": "Patient", "type": "select",
         "options": opts(Patient.objects.order_by("name"), request.GET.get("patient"))},
        {"name": "clinician", "label": "Clinician", "type": "select",
         "options": opts(Clinician.objects.order_by("name"))},
        {"name": "date", "label": "Date", "type": "date", "value": date.today().isoformat(), "required": True},
        {"name": "reason", "label": "Reason", "required": True},
        {"name": "diagnosis", "label": "Diagnosis"},
        {"name": "notes", "label": "Notes", "type": "textarea"},
    ]

    def save(data):
        visit = Visit(patient_id=data["patient"] or None, clinician_id=data["clinician"] or None,
                      date=data["date"], reason=data["reason"], diagnosis=data["diagnosis"], notes=data["notes"])
        visit.full_clean()
        visit.save()
        return "/patients/%s/" % visit.patient_id
    return form_page(request, "New visit", fields, save, "/visits/")


def prescription_new(request):
    visit = get_object_or_404(Visit, pk=request.GET.get("visit") or request.POST.get("visit"))
    fields = [
        {"name": "drug", "label": "Drug", "required": True},
        {"name": "dosage", "label": "Dosage", "required": True},
        {"name": "duration_days", "label": "Duration (days)", "type": "number", "value": "5", "required": True},
    ]

    def save(data):
        item = Prescription(visit=visit, drug=data["drug"], dosage=data["dosage"],
                            duration_days=int(data["duration_days"]))
        item.full_clean()
        item.save()
        return "/patients/%s/" % visit.patient_id
    return form_page(request, "Prescribe for %s" % visit.patient.name, fields, save, "/patients/%s/" % visit.patient_id)
