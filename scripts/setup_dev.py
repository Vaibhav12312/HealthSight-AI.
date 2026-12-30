#!/usr/bin/env python3
"""Safe cross-platform development setup script for HealthSight AI."""
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent


def run(cmd, cwd=ROOT):
    print(f"> {' '.join(cmd)}")
    subprocess.run(cmd, cwd=cwd, check=True)


def main():
    env_file = ROOT / ".env"
    if not env_file.exists():
        shutil.copy(ROOT / ".env.example", env_file)
        print("Created .env from .env.example (review credentials before running).")

    venv_dir = ROOT / "backend" / ".venv"
    if not venv_dir.exists():
        run([sys.executable, "-m", "venv", str(venv_dir)])

    pip_bin = venv_dir / ("Scripts/pip.exe" if sys.platform == "win32" else "bin/pip")
    py_bin = venv_dir / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    run([str(pip_bin), "install", "--upgrade", "pip"])
    run([str(pip_bin), "install", "-r", "requirements.txt"], cwd=ROOT / "backend")
    run([str(py_bin), "manage.py", "migrate"], cwd=ROOT / "backend")
    run([str(py_bin), "manage.py", "seed_healthsight"], cwd=ROOT / "backend")

    if shutil.which("npm"):
        run(["npm", "install"], cwd=ROOT / "frontend")
    print("HealthSight AI development setup complete.")


if __name__ == "__main__":
    main()
