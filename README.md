# E-Health Records

> Project #84 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A Django + SQLite electronic health record for a small clinic: patients, clinicians, visits, diagnoses and prescriptions.

## Features

- Patient registry with date of birth, blood type and district
- Clinician directory
- Visit records with reason, diagnosis and notes
- Prescriptions linked to a visit
- Patient profile with the full visit and prescription history
- Future-dated visits are rejected

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python manage.py migrate --run-syncdb
python manage.py seed
python manage.py runserver
```

Open http://127.0.0.1:8000. The SQLite file is created next to `manage.py`.

## Test

```bash
python manage.py test
```

## Layout

| File | Purpose |
|------|---------|
| `app/models.py` | Data model |
| `app/views.py` | Pages and workflows |
| `app/tests.py` | Tests |
| `app/management/commands/seed.py` | Demo data |

## How it works

Visits belong to a patient and a clinician; prescriptions belong to a visit. The patient profile walks those relations, so the history is always assembled from the source rows. `Visit.clean()` rejects future dates and the form calls `full_clean()` before saving.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 5: Flagship & Portfolio-Level.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/e-health-records)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t e-health-records .
docker run -p 8000:8000 -e PORT=8000 e-health-records
```
