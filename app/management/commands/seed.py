from django.core.management.base import BaseCommand

from app.models import Clinician, Patient, Prescription, Visit


class Command(BaseCommand):
    help = "Create demo clinic records"

    def handle(self, *args, **options):
        if Clinician.objects.filter(email="mugisha@clinic.rw").exists():
            self.stdout.write("Demo data already present.")
            return
        aline = Patient.objects.create(name="Aline Uwase", dob="1998-04-12", phone="0788000081",
                                      blood_type="O+", district="Gasabo")
        eric = Patient.objects.create(name="Eric Niyonzima", dob="1985-09-30", phone="0788000082",
                                     blood_type="A+", district="Kicukiro")
        mugisha = Clinician.objects.create(name="Dr. Mugisha", specialty="General medicine", email="mugisha@clinic.rw")
        uwase = Clinician.objects.create(name="Dr. Uwase", specialty="Paediatrics", email="uwase@clinic.rw")
        v1 = Visit.objects.create(patient=aline, clinician=mugisha, date="2026-11-20", reason="Fever",
                                  diagnosis="Malaria", notes="Rapid test positive")
        Visit.objects.create(patient=eric, clinician=uwase, date="2026-11-25", reason="Check-up",
                             diagnosis="Healthy", notes="")
        Prescription.objects.create(visit=v1, drug="Artemether", dosage="80mg twice daily", duration_days=3)
        self.stdout.write("Clinic demo data created.")
