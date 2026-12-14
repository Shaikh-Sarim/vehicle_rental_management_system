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

## Vehicle photo storage on Vercel

Local development stores uploaded photos under `app/static/images`. Vercel deployments use Vercel Blob so uploads persist across deployments.

Create a **public** Blob store from the Vercel project's Storage tab, connect it to this project for Production (and Preview if used), then redeploy. The connection provides the Blob credentials the app needs; do not add them to source code. Public access is required because the vehicle gallery displays the stored image URLs directly.

Uploads currently pass through the FastAPI function, so keep each request below Vercel's 4.5 MB request-body limit. Larger uploads need a browser-direct upload flow.

## Tests

```powershell
pytest -q
```
