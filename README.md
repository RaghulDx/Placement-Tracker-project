# PlacementPrep — Company-wise placement prep for VIT students

Helps students answer: "TCS is coming for campus placements — what do I actually need to
study, and what kind of questions can I expect?"

For each company it shows:
- **What to expect** — rounds, duration, pattern, with a "last verified" note and disclaimer
- **What to study** — a weighted topic checklist students can tick off (progress saved per login)
- **Questions** — MCQ/coding/technical/HR questions, filterable by round/topic/type, ranked by
  "I was asked this too" counts, each tagged `sample / demo` or `student-submitted`
- **Experiences** — student-submitted write-ups of actual interview rounds and outcomes
- **Contribute** — forms for students to submit new questions/experiences (go to an admin
  moderation queue before they appear publicly)

## Stack

- Backend: FastAPI + SQLAlchemy + SQLite (swap to another DB by setting `DATABASE_URL`)
- Frontend: React (Vite) + react-router
- Auth: JWT, passwords hashed with `bcrypt` directly

## Important: content honesty

Seeded content is clearly labeled:
- `source: "sample"` — written by the project author based on **commonly reported, public**
  exam-pattern descriptions (TCS NQT structure etc., verified via web search as of 2026-12),
  **not** leaked or guaranteed real questions.
- `source: "student"` — submitted by actual students through the Contribute tab, after
  admin approval.

Every round also has a `last_verified` field and `source_note` — **always cross-check with
the official drive notification** before relying on a pattern. Keep adding real, verified
content through the app as drives happen.

## Running it locally (Windows)

### 1. Backend

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed.py          # creates tables + seed data + admin account (first run only)
uvicorn app.main:app --reload --port 8000
```

API now at `http://127.0.0.1:8000` (docs at `/docs`).

Admin login (change the password after first login): `admin@vit.edu` / `admin123`

### 2. Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

App now at `http://localhost:5173`.

## Extending it

- Add more companies / rounds / topics / questions either via `seed.py`, the `/docs` Swagger UI
  (as an admin), or by promoting the Contribute flow (submit as a student, approve as admin).
- To switch from SQLite to MySQL/Postgres for a larger deployment, set the `DATABASE_URL`
  environment variable (e.g. `mysql+pymysql://user:pass@host/dbname`) before running the backend,
  and install the matching driver.
- `JWT_SECRET` environment variable should be set to a real secret before any real deployment —
  it currently defaults to a dev value.

## What's intentionally out of scope (vs. the original CareerMate concept)

No resume parsing, ML readiness scoring, or LLM-generated questions — this build focuses on a
curated + crowd-sourced, company-specific prep flow, which is more directly useful for "a
specific company is visiting next week" than a general career-matching engine.
