#!/usr/bin/env python3
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
subprocess.run(["npm", "run", "dev"], cwd=ROOT / "frontend", check=True)
