# Job Tracker

A web app for job seekers to keep a company-wise list of their job applications.

- Paste a job post (text or screenshot) and the app extracts the details into a table.
- Add interview rounds to each application and see them on a timeline.
- Later: build a company-wise interview question bank with difficulty, revision count
  and a calculated confidence score.
- Later: take an AI mock interview that asks from those questions and scores each answer.

## Stack

- **Backend:** Python, Django, Django REST Framework, Postgres, JWT login
- **Frontend:** React with Vite, TailwindCSS, React Router, TanStack Query

## Phases

- [x] Phase 1 Setup and accounts
- [x] Phase 2 Companies and applications
- [x] Phase 3 Interview rounds and timeline
- [x] Phase 4 Paste or screenshot extraction
- [ ] Phase 5 Dashboard, export and hardening
- [ ] Phase 6 Question bank and confidence score
- [ ] Phase 7 AI mock interview and scoring

## Setup (Windows PowerShell)

You need Python 3.12 or newer (developed on 3.14), Node 20.19 or newer, and PostgreSQL.

**1. Create the database.** Open psql as the Postgres admin:

```powershell
psql -U postgres -h 127.0.0.1
```

Then run this with your own password. `CREATEDB` lets Django create the test database.

```sql
CREATE ROLE job_tracker WITH LOGIN CREATEDB PASSWORD 'choose-a-password';
CREATE DATABASE job_tracker OWNER job_tracker;
\q
```

**2. Set up the backend.** From the repo root:

```powershell
cd backend
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Open `backend/.env`. Set `SECRET_KEY` to the printed value and `DB_PASSWORD` to the
password from step 1. Then:

```powershell
python manage.py migrate
```

**3. Set up the frontend.** From the repo root:

```powershell
cd frontend
npm install
```

## Run

Once, from the repo root, install the tool that runs both servers together:

```powershell
npm install
```

Then start the backend and frontend with one command. Ctrl+C stops both.

```powershell
npm start
```

Open http://localhost:5173.

To run one server alone, use `npm run backend` or `npm run frontend`.

`.\first.bat` opens a prompt in `backend/` with the virtualenv active. In that prompt, `pm`
is short for `python manage.py`:

```powershell
pm migrate
pm check
pm test
```

In any other PowerShell window, use `.\pm migrate` from `backend/`.

## Test

```powershell
# in backend/, with the virtualenv active
python manage.py test

# in frontend/
npm test
```

## AI extraction

Set these in `backend/.env`, then restart the backend. Without a key, everything else
still works and `/api/extract` returns a 503 error.

```
AI_PROVIDER=gemini
AI_MODEL=<model name>
AI_API_KEY=<your key>
AI_TIMEOUT_SECONDS=30
```

To check the quality on your own posts, replace the placeholder files in
`backend/tests/fixtures/posts/` (a `.txt` post and a `.json` with the expected result), then:

```powershell
pm eval_extraction            # every post, one real API call each
pm eval_extraction post_03    # only this one
```

## Docs

- [CLAUDE.md](CLAUDE.md): product, stack and project rules
- [docs/decisions.md](docs/decisions.md): choices made along the way
