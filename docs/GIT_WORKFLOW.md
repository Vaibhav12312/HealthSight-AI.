# Git Version Control Workflow Guide

## 1. Initialize Repository & Connect Remote
```bash
git init -b main
git add .
git commit -m "chore: initialize HealthSight AI with enterprise DevOps ecosystem"
git branch -M main
git remote add origin https://github.com/<your-org>/HealthSight-AI.git
git push -u origin main
git checkout -b develop
git push -u origin develop
```

## 2. Daily Feature Branch Workflow
```bash
git checkout develop && git pull origin develop
git checkout -b feature/HS-101-triage-alerts
# ... make changes & run tests ...
git add -A
git commit -m "feat(triage): add clinician escalation sign-off alerts"
git push -u origin feature/HS-101-triage-alerts
```

## 3. Resolving Merge Conflicts Safely
```bash
git fetch origin
git checkout feature/HS-101-triage-alerts
git rebase origin/develop
# Resolve conflicts in affected files, run tests, then:
git add <resolved-files>
git rebase --continue
git push --force-with-lease
```

## 4. Tagging & Semantic Releases
```bash
git checkout main && git pull origin main
git merge --no-ff release/v1.0.0 -m "chore(release): merge release v1.0.0"
git tag -a v1.0.0 -m "Release v1.0.0 - HealthSight AI Enterprise Platform"
git push origin main --tags
```
