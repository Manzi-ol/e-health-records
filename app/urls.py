from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("patients/", views.patients, name="patients"),
    path("patients/new/", views.patient_new, name="patient_new"),
    path("patients/<int:pk>/", views.patient_detail, name="patient_detail"),
    path("clinicians/", views.clinicians, name="clinicians"),
    path("clinicians/new/", views.clinician_new, name="clinician_new"),
    path("visits/", views.visits, name="visits"),
    path("visits/new/", views.visit_new, name="visit_new"),
    path("prescriptions/new/", views.prescription_new, name="prescription_new"),
]
