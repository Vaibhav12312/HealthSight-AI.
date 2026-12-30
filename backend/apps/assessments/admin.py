from django.contrib import admin
from .models import ClinicalAssessment, RiskAssessment, RiskHistory
admin.site.register([ClinicalAssessment, RiskAssessment, RiskHistory])
