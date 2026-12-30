from datetime import date
from django.conf import settings
from django.db import models
from apps.accounts.models import Department
from common.models import UUIDSoftDeleteModel


class Patient(UUIDSoftDeleteModel):
    GENDER_CHOICES = (("MALE", "Male"), ("FEMALE", "Female"), ("OTHER", "Other"), ("UNKNOWN", "Prefer not to say"))
    STATUS_CHOICES = (("ACTIVE", "Active"), ("ADMITTED", "Admitted"), ("DISCHARGED", "Discharged"), ("CRITICAL", "Critical"), ("INACTIVE", "Inactive"))
    BLOOD_GROUP_CHOICES = (("A+", "A+"), ("A-", "A-"), ("B+", "B+"), ("B-", "B-"), ("AB+", "AB+"), ("AB-", "AB-"), ("O+", "O+"), ("O-", "O-"), ("UNKNOWN", "Unknown"))

    mrn = models.CharField(max_length=32, unique=True, db_index=True)
    first_name = models.CharField(max_length=100, db_index=True)
    last_name = models.CharField(max_length=100, db_index=True)
    date_of_birth = models.DateField(db_index=True)
    gender = models.CharField(max_length=16, choices=GENDER_CHOICES, default="UNKNOWN", db_index=True)
    blood_group = models.CharField(max_length=10, choices=BLOOD_GROUP_CHOICES, default="UNKNOWN")
    phone_number = models.CharField(max_length=30, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    address = models.TextField(blank=True, default="")
    emergency_contact_name = models.CharField(max_length=150, blank=True, default="")
    emergency_contact_phone = models.CharField(max_length=30, blank=True, default="")
    primary_diagnosis_category = models.CharField(max_length=120, blank=True, default="General Medicine", db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="ACTIVE", db_index=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="patients")
    primary_physician = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="primary_patients")
    assigned_nurses = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name="assigned_patients")
    smoking_status = models.CharField(max_length=30, blank=True, default="UNKNOWN")
    height_cm = models.FloatField(null=True, blank=True)
    weight_kg = models.FloatField(null=True, blank=True)
    is_synthetic = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["last_name", "first_name"]), models.Index(fields=["department", "status"])]

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def age(self) -> int:
        today = date.today()
        return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))

    @property
    def bmi(self) -> float | None:
        if self.height_cm and self.weight_kg and self.height_cm > 0:
            h = self.height_cm / 100.0
            return round(self.weight_kg / (h * h), 1)
        return None
