from datetime import date, timedelta
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Clinician, Patient, Prescription, Visit


class ClinicTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.patient = Patient.objects.create(name="Aline Uwase", dob="1998-04-12", blood_type="O+", district="Gasabo")
        cls.clinician = Clinician.objects.create(name="Dr. Mugisha", specialty="General", email="m@clinic.rw")
        cls.visit = Visit.objects.create(patient=cls.patient, clinician=cls.clinician,
                                         date="2026-11-20", reason="Fever", diagnosis="Malaria")

    def test_pages_render(self):
        for url in ["/", "/patients/", "/patients/%s/" % self.patient.pk, "/clinicians/", "/visits/", "/visits/new/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_create_patient(self):
        r = self.client.post("/patients/new/", {"name": "Eric", "dob": "1990-01-01", "blood_type": "A+", "district": "Huye"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Patient.objects.count(), 2)

    def test_future_visit_rejected(self):
        future = (date.today() + timedelta(days=3)).isoformat()
        r = self.client.post("/visits/new/", {"patient": self.patient.pk, "clinician": self.clinician.pk,
                                              "date": future, "reason": "Check"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Visit.objects.count(), 1)
        self.assertContains(r, "cannot be in the future")

    def test_prescription_linked_to_visit(self):
        self.client.post("/prescriptions/new/", {"visit": self.visit.pk, "drug": "Artemether",
                                                 "dosage": "80mg", "duration_days": "3"})
        self.assertEqual(Prescription.objects.get().visit, self.visit)

    def test_patient_detail_shows_history(self):
        Prescription.objects.create(visit=self.visit, drug="Artemether", dosage="80mg", duration_days=3)
        r = self.client.get("/patients/%s/" % self.patient.pk)
        self.assertContains(r, "Malaria")
        self.assertContains(r, "Artemether")

    def test_duplicate_clinician_email_rejected(self):
        r = self.client.post("/clinicians/new/", {"name": "Copy", "specialty": "General", "email": "m@clinic.rw"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Clinician.objects.count(), 1)
        self.assertContains(r, "already exists")

    def test_seed_is_idempotent(self):
        out = StringIO()
        call_command("seed", stdout=out)
        count = Patient.objects.count()
        call_command("seed", stdout=out)
        self.assertEqual(Patient.objects.count(), count)
        self.assertGreaterEqual(count, 3)
