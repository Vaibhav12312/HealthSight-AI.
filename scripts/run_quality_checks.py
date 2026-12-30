#!/usr/bin/env python3
"""Run Python (Ruff, MyPy, Bandit) and JavaScript (ESLint, Prettier) quality checks."""
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent.parent


def run_if_installed(tool, cmd, cwd):
    if shutil.which(tool):
        print(f"=== Running {' '.join(cmd)} ===")
        subprocess.run(cmd, cwd=cwd, check=True)
    else:
        print(f"[SKIP] {tool} is not installed in PATH.")


def main():
    run_if_installed("ruff", ["ruff", "check", "."], ROOT / "backend")
    run_if_installed("ruff", ["ruff", "format", "--check", "."], ROOT / "backend")
    run_if_installed("mypy", ["mypy", "apps/", "common/", "config/"], ROOT / "backend")
    run_if_installed("bandit", ["bandit", "-r", "apps/", "common/", "-ll"], ROOT / "backend")
    run_if_installed("npm", ["npm", "run", "lint"], ROOT / "frontend")
    run_if_installed("npx", ["npx", "prettier", "--check", "src/**/*.{js,jsx,css}"], ROOT / "frontend")


if __name__ == "__main__":
    main()
