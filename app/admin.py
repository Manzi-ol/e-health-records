from django.contrib import admin

from .models import Clinician, Patient, Prescription, Visit

admin.site.register([Patient, Clinician, Visit, Prescription])
