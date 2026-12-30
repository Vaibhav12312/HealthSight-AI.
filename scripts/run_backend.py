#!/usr/bin/env python3
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
subprocess.run([sys.executable, "manage.py", "runserver", "0.0.0.0:8000"], cwd=ROOT / "backend", check=True)
