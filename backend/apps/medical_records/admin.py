from django.contrib import admin
from .models import Allergy, Medication, PatientMedicalRecord, VitalSign
admin.site.register([PatientMedicalRecord, Allergy, Medication, VitalSign])
