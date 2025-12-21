# Scholarships App (Internal)

Private-use web application that discovers, deduplicates, filters, and prepares scholarship applications for U.S. high school students.

## Repo layout

- `apps/web`: Next.js (App Router) frontend
- `apps/api`: FastAPI backend + PostgreSQL/SQLite data layer

## Local development (Phase 1 outcome: app runs)

### 1) Configure environment

Copy `.env.example` to `.env` and adjust as needed.

### 2) Start Postgres (recommended)

```bash
docker compose up -d
```

### 3) Run database migrations

```bash
python3 -m pip install --user -r apps/api/requirements.txt
PYTHONPATH=apps/api API_DATABASE_URL=postgresql+psycopg://scholarships:scholarships@localhost:5432/scholarships \
  python3 -m alembic -c apps/api/alembic.ini upgrade head
```

### 4) Run backend API

```bash
PYTHONPATH=apps/api API_DATABASE_URL=postgresql+psycopg://scholarships:scholarships@localhost:5432/scholarships \
  python3 -m uvicorn app.main:app --reload --port 8000
```

Health check: `http://localhost:8000/healthz`

### 5) Run frontend

```bash
cd apps/web
npm run dev
```

Open: `http://localhost:3000`
