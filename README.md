# JobTrail

Save every job you apply to, and follow each interview round from first call to final result, all in one place.

Paste a job post or a screenshot, check the details the app extracts, and keep a clear timeline of rounds for every company.

> Status: in development. Phases 1 to 5 are release 1. The question bank and the AI interview come later.

## Features

**Release 1 (job posts)**

- Register, log in and keep your data private to your account
- Paste text or upload a screenshot of a job post, then review the extracted details before saving
- Details captured: company, role, email, phone, contact person, location, work mode, experience, salary, skills, link, deadline
- Applications table with search, status filter and sorting
- Interview rounds per application, shown as a timeline with date, time, result and notes
- Dashboard with status counts and upcoming rounds
- CSV export and account deletion

**Planned**

- Company-wise question bank with difficulty, revision count and a confidence level that rises as you revise
- AI mock interview built from the questions you saved

## Tech stack

| Layer | Choice |
| --- | --- |
| Frontend | React (Vite), TailwindCSS, React Router, TanStack Query |
| Backend | Python, Django, Django REST Framework |
| Database | MySQL |
| Login | JWT (access token and refresh token in an httpOnly cookie) |
| Extraction | AI model that reads text and images, called from the backend only |

## Project structure

```text
jobtrail/
  backend/    Django project (apps: accounts, jobs; later: questions, interviews)
  frontend/   React app
  docs/       decisions and notes
  README.md
```

## Getting started

Exact commands will be added as each phase is built. Typical setup:

1. Create a MySQL database and copy `.env.example` to `.env` in `backend/`, then fill in the values.
2. Backend: create a virtual environment, install requirements, run migrations, start the server.
3. Frontend: install packages and start the dev server.

Never commit `.env` or API keys.

## Roadmap

- [ ] Phase 1: setup and accounts
- [ ] Phase 2: companies and applications
- [ ] Phase 3: interview rounds and timeline
- [ ] Phase 4: extraction from text or screenshot
- [ ] Phase 5: dashboard, CSV export and hardening
- [ ] Phase 6: question bank with revision count and confidence
- [ ] Phase 7: AI interview from your own questions

## Privacy

Text and screenshots you paste are sent to an AI provider to extract the details. Each user can only see their own data. You can delete your account and all your data at any time.

## License

To be decided.
