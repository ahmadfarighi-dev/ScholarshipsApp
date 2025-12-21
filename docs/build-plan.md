## Phase-by-phase build checklist

### Phase 1: Project Setup ✅

- Next.js app: `apps/web`
- FastAPI app: `apps/api`
- DB: Postgres via `docker-compose.yml` (SQLite supported for dev)
- Env structure: `.env.example`
- Basic auth: `/auth/register`, `/auth/login`

### Phase 2: Database & Models ✅

- `students`, `scholarships`, `applications`, `audit_logs` (+ `users` for auth)
- Alembic migration: `apps/api/alembic/versions/0001_init_core_tables.py`

### Phase 3: Scholarship Ingestion (next)

- Add source config file (`sources.yml`) with:
  - allowed domains / TOS whitelist
  - robots checks
  - rate limits / concurrency
- Playwright scraper runner (cron-friendly)
- Normalization + dedup (already scaffolded in `app/services/dedup.py`)
- Persist cleaned scholarships using `app/services/ingestion.py`

### Phase 4: Filtering & Search

- Implement filter/query parameters in `GET /scholarships`
- Degrade gracefully by treating missing/unknown fields as “include unless explicitly excluded”
- Add UI filter panel wired to query params

### Phase 5: AI Matching

- Eligibility scoring endpoint:
  - returns `score` (0–100) + explanation
  - uses student profile + scholarship record + “missing data penalties”
- Ranking: \(rank = w_e * eligibility + w_a * award + w_u * urgency\)

### Phase 6: Application Automation

- Site whitelist + robots/TOS enforcement
- Playwright form auto-fill + uploads
- Stop-before-submit confirmation step
- CAPTCHA detection + fallback

### Phase 7: Audit & Proof

- Persist action logs (`audit_logs`)
- Store HTML snapshots/screenshots and link via `proof_url`
- Encrypt sensitive uploads; rotate keys

### Phase 8: Deployment

- Vercel for `apps/web`
- Fly.io/Railway for `apps/api` + ingestion worker
- Cron for weekly scans
- HTTPS + secrets management
