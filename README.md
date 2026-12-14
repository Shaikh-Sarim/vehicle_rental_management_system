# Vehicle Rental Management System

A FastAPI and PostgreSQL vehicle rental management application.

## Architecture

The complete planning blueprint is at `docs/architecture/VRMS-Architecture-Blueprint.md`.

## Local setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/health`.

## Tests

```powershell
pytest -q
```
