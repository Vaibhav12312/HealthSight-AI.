# Pytest Automated Testing & Coverage Guide

## Running Tests
```bash
cd backend
pytest                                         # Full suite with coverage gate (>=80%)
pytest -v                                      # Verbose output
pytest -q                                      # Quiet summary
pytest -n auto                                 # Parallel execution via pytest-xdist
pytest --cov=apps --cov-report=term-missing    # Line-by-line missing coverage report
pytest --cov=apps --cov-report=html            # Generate browsable htmlcov/index.html
pytest -m unit                                 # Fast unit tests
pytest -m integration                          # API, DB, and ChromaDB integration tests
pytest -m security                             # Auth, RBAC, audit immutability, SQLi tests
python tests/test_standalone_engines.py -v     # Pure-Python core engines (zero external DB)
```
All tests use 100% synthetic data, isolated test databases/Chroma directories, and mock LLM/embedding adapters so no paid external APIs are required.
