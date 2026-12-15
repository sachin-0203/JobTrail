# Job Tracker

A web app for job seekers to keep a company-wise list of their job applications.

## What it does

- **Add a job** by pasting a post or a screenshot. An AI provider suggests the details, and
  nothing is saved until you check them and press Save. You can also fill the form by hand.
- **Track applications** in a searchable table with statuses, and download it as a CSV file.
- **Plan interviews** with rounds on a timeline for each application.
- **See what is next** on a dashboard with status counts, upcoming rounds and deadlines.
- **Manage your account**: change your password, or delete the account with all its data.

Each user sees only their own data.

## Stack

- **Backend:** Python, Django, Django REST Framework, Postgres, JWT login
- **Frontend:** React with Vite, TailwindCSS, React Router, TanStack Query

## Phases

- [x] Phase 1 Setup and accounts
- [x] Phase 2 Companies and applications
- [x] Phase 3 Interview rounds and timeline
- [x] Phase 4 Paste or screenshot extraction
- [x] Phase 5 Dashboard, export and hardening
- [ ] Phase 6 Question bank and confidence score
- [ ] Phase 7 AI mock interview and scoring

## Not built yet

- **Question bank:** interview questions for each company, with difficulty, revision count
  and a calculated confidence score.
- **AI mock interview:** asks from those questions and scores each answer.

## Setup without Docker (Windows PowerShell)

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

**3. Install the JavaScript packages.** From the repo root:

```powershell
npm install
npm install --prefix frontend
```

**4. Start both servers.** Ctrl+C stops both.

```powershell
npm start
```

Open http://localhost:5173. To run one server alone, use `npm run backend` or
`npm run frontend`.

`.\first.bat` opens a prompt in `backend/` with the virtualenv active. In that prompt, `pm`
is short for `python manage.py`, such as `pm migrate`. In any other PowerShell window, use
`.\pm migrate` from `backend/`.

## Setup with Docker

You need Docker with Compose, such as Docker Desktop. Create `backend/.env` as in step 2
above (you can use any `DB_PASSWORD`, and Python is not needed). Keep `DEBUG=True` on your own
computer, because production mode needs HTTPS. Then, from the repo root:

```powershell
docker compose --env-file backend/.env up --build
```

Open http://localhost:8080. Migrations run by themselves. Docker has its own database, so
it does not show the data from a setup without Docker.

```powershell
docker compose --env-file backend/.env down            # stop, keep the data
docker compose --env-file backend/.env down --volumes  # stop and delete the data
```

## Environment variables

All of them are set in `backend/.env`, which is never committed. Restart the backend after
a change.

| Name | Needed | Meaning |
|---|---|---|
| `SECRET_KEY` | Yes | Signs the login tokens. Long, random and secret. |
| `DEBUG` | No | `True` only for development. The default, `False`, turns on HTTPS and secure cookies. |
| `ALLOWED_HOSTS` | Yes | Comma-separated host names the app answers to. Keep `localhost` for the Docker health check. |
| `CORS_ALLOWED_ORIGINS` | No | Comma-separated origins, only if the frontend runs on another origin. |
| `CSRF_TRUSTED_ORIGINS` | No | Comma-separated trusted origins, in the same form. |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Yes | The Postgres database and login. |
| `DB_HOST`, `DB_PORT` | No | Default `127.0.0.1` and `5432`. Docker sets its own. |
| `NUM_PROXIES` | No | Number of trusted reverse proxies in front of Django. Default `0`. |
| `DOCKER_NUM_PROXIES` | No | The same, for Docker. Default `1`, the included nginx. |
| `AI_PROVIDER` | For extraction | `gemini` |
| `AI_MODEL` | For extraction | The model name. |
| `AI_FALLBACK_MODEL` | No | Tried once when `AI_MODEL` is overloaded or too slow. |
| `AI_API_KEY` | For extraction | The provider's key. Without it, extraction returns a 503 error and the rest works. |
| `AI_TIMEOUT_SECONDS` | No | Default `30`. Both models share this time, so use at least 20 with a backup model. |
| `AI_DAILY_LIMIT` | No | The most extractions one user can run in a day. Default `50`. |

## Tests and checks

These are the checks that GitHub Actions runs on every push and pull request. None of them
calls the real AI provider. CI also builds and starts the Docker setup.

```powershell
# in backend/
.\pm check
.\pm makemigrations --check --dry-run
.\pm test

# in frontend/
npm run lint
npm test
npm run build
```

### Extraction quality

`eval_extraction` runs the **real** AI provider on the posts in
`backend/tests/fixtures/posts/` and compares the results with the expected values. Replace
the placeholder `.txt` and `.json` files with real posts first. Each post is one or two API
calls, which can cost money.

```powershell
# in backend/
.\pm eval_extraction            # every post
.\pm eval_extraction post_03    # only this one
```

## Project structure

```
backend/
  config/            settings, URLs, health check, log privacy
  accounts/          users, login, password, account deletion
  jobs/              companies, applications, rounds, dashboard
    services/        business logic: export, extraction, daily limit
      providers/     one file for each AI provider
    management/      the eval_extraction command
  tests/fixtures/    posts for eval_extraction
frontend/
  src/api/           API helper with token refresh
  src/auth/          login state and protected routes
  src/pages/         one file for each page
  src/applications/  application table, form and dialogs
  src/rounds/        interview timeline
  src/extraction/    job post input and extracted rounds
  src/account/       password and account deletion forms
  src/components/    shared pieces
docs/decisions.md    choices made along the way, and the production checklist
docker-compose.yml   Postgres, backend and frontend
.github/workflows/   CI
```

## Docs

- [CLAUDE.md](CLAUDE.md): product, stack and project rules
- [docs/decisions.md](docs/decisions.md): choices made along the way and the production checklist
