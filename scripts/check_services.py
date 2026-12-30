#!/usr/bin/env python3
"""Check readiness of HealthSight backend, PostgreSQL, ChromaDB, and Redis endpoints."""
import json
import os
import urllib.request

HEALTH_URL = os.environ.get("HEALTHSIGHT_HEALTH_URL", "http://localhost:8000/api/v1/system/health/")


def main():
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=5) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            print(f"[OK] {HEALTH_URL} -> {payload}")
    except Exception as exc:
        print(f"[FAIL] Could not reach {HEALTH_URL}: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
