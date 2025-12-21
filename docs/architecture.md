## System architecture (target)

### Components

- **Next.js (`apps/web`)**: internal UI (profile, filters, ranking, application prep).
- **FastAPI (`apps/api`)**: API + auth + ingestion endpoints + matching logic.
- **PostgreSQL** (prod) / **SQLite** (dev): normalized storage for students, scholarships, applications, audit logs.
- **Ingestion worker (Phase 3+)**: Playwright-based scrapers + normalizer + deduper; runs on cron.
- **File storage (Phase 6+)**: S3-compatible bucket (essays, transcripts, screenshots/HTML proof), encrypted at rest.

### Data flow (ingestion)

1. Source config defines allowed domains + robots + rate limits.
2. Playwright fetches pages; extraction outputs normalized scholarship records.
3. Dedup engine:
   - **Fingerprint** (SHA256) for exact-ish duplicates
   - **Fuzzy duplicate** checks for near-matches
   - Merge rules keep newest fields, preserve earliest deadline, union eligibility.
4. Clean scholarships stored in `scholarships` with `hash_fingerprint` and `last_verified`.

### Data flow (matching + prep)

1. Student profile stored in `students`.
2. Filter/search runs with graceful handling of missing scholarship fields.
3. AI scoring returns **0–100 match score + explanation**, ranked by **eligibility + award + urgency**.
4. Application prep automates form filling and uploads, but **stops before final submit**.
5. Audit/proof logs every action and stores screenshots/HTML proofs.

### Hosting (low cost)

- **Frontend**: Vercel.
- **API + worker**: Railway or Fly.io (or a single Fly machine running both API + cron worker initially).
- **DB**: Railway Postgres (or Supabase free tier if acceptable).
