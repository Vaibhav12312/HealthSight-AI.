"""
Synthetic Load Testing Suite for HealthSight AI using Locust.
Run against local/staging ONLY (never run destructive load against production):
  locust -f infrastructure/load_tests/locustfile.py --host=http://localhost:8000
"""

import os
from locust import HttpUser, between, task


class HealthSightClinicianUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        email = os.environ.get("LOADTEST_EMAIL", "doctor@healthsight.local")
        password = os.environ.get("LOADTEST_PASSWORD", "HealthSight!Demo2026")
        resp = self.client.post("/api/v1/auth/login/", json={"email": email, "password": password})
        if resp.status_code == 200:
            token = resp.json().get("access", "")
            self.client.headers.update({"Authorization": f"Bearer {token}"})

    @task(4)
    def view_dashboard_analytics(self):
        self.client.get("/api/v1/analytics/dashboard/", name="GET /analytics/dashboard/")

    @task(4)
    def list_and_search_patients(self):
        self.client.get("/api/v1/patients/?page=1", name="GET /patients/")
        self.client.get("/api/v1/patients/?search=Hypertension", name="GET /patients/?search=")

    @task(2)
    def query_rag_assistant(self):
        self.client.post(
            "/api/v1/rag/query/",
            json={"query": "What are blood pressure measurement fundamentals?", "relevance_threshold": 0.1},
            name="POST /rag/query/",
        )

    @task(1)
    def check_health(self):
        self.client.get("/api/v1/system/health/", name="GET /system/health/")
