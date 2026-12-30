#!/usr/bin/env python3
"""Run backend Pytest suite and frontend Vitest suite."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent


def main():
    env = os.environ.copy()
    env.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.testing")
    env.setdefault("LLM_PROVIDER", "mock")
    env.setdefault("EMBEDDING_PROVIDER", "mock")

    if shutil.which("pytest"):
        subprocess.run(["pytest", "--cov=apps", "--cov-report=term-missing"], cwd=ROOT / "backend", env=env, check=True)
    else:
        subprocess.run([sys.executable, "tests/test_standalone_engines.py", "-v"], cwd=ROOT / "backend", env=env, check=True)

    if shutil.which("npm"):
        subprocess.run(["npm", "run", "test", "--", "--run"], cwd=ROOT / "frontend", check=True)


if __name__ == "__main__":
    main()
