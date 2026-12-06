from datetime import date

from django.core.exceptions import ValidationError
from django.db import models


class Patient(models.Model):
    BLOOD = [("O-", "O-"), ("O+", "O+"), ("A-", "A-"), ("A+", "A+"),
             ("B-", "B-"), ("B+", "B+"), ("AB-", "AB-"), ("AB+", "AB+")]
    name = models.CharField(max_length=80)
    dob = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    blood_type = models.CharField(max_length=3, choices=BLOOD, blank=True)
    district = models.CharField(max_length=60, blank=True)

    def __str__(self):
        return self.name


class Clinician(models.Model):
    name = models.CharField(max_length=80)
    specialty = models.CharField(max_length=80)
    email = models.EmailField(unique=True)

    def __str__(self):
        return "%s (%s)" % (self.name, self.specialty)


class Visit(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="visits")
    clinician = models.ForeignKey(Clinician, on_delete=models.PROTECT, related_name="visits")
    date = models.DateField()
    reason = models.CharField(max_length=120)
    diagnosis = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-date", "-id"]

    def clean(self):
        if self.date and self.date > date.today():
            raise ValidationError("Visit date cannot be in the future.")

    def __str__(self):
        return "%s - %s" % (self.patient, self.date)


class Prescription(models.Model):
    visit = models.ForeignKey(Visit, on_delete=models.CASCADE, related_name="prescriptions")
    drug = models.CharField(max_length=80)
    dosage = models.CharField(max_length=80)
    duration_days = models.PositiveIntegerField(default=5)

    def clean(self):
        if self.duration_days is not None and self.duration_days <= 0:
            raise ValidationError("Duration must be at least one day.")

    def __str__(self):
        return self.drug
