# Job Tracker

This web app is built step by step, in phases. Do not build anything beyond the
phase the user gives you. The phase checklist is in `README.md`.

## PRODUCT

A job seeker keeps a company-wise list of job applications. They paste a job post
(text or screenshot) and the app extracts the details into a table. They add interview
rounds to each application and see them on a timeline. Later phases: a company-wise
interview question bank with difficulty, revision count and a calculated confidence
score, and an AI mock interview that asks from those questions and scores each answer.

## STACK

- Backend: Python, Django, Django REST Framework, Postgres, JWT login
  (djangorestframework-simplejwt)
- Frontend: React with Vite, TailwindCSS, React Router, TanStack Query
- Repo layout: one repository with `backend/` and `frontend/` folders
- Config through a `.env` file. Commit a `.env.example`. Never commit secrets.
- `TIME_ZONE = "Asia/Kolkata"`, `USE_TZ = True`. "Today" always means today in this timezone.
- In development, the Vite dev server proxies `/api` to Django so both share one origin.

## RULES

1. Every record belongs to one user. Every query must be filtered by `request.user`.
   A user must never read or change another user's data, and each phase needs tests
   that prove it (expect 404 for another user's records).
2. Keep apps small and separate: accounts, jobs (later: questions, interviews).
3. Put business logic in service functions, not in views.
4. Validate all input in serializers. Return clear error messages.
5. Every screen needs loading, empty and error states and must work on a phone.
6. Write tests for each feature. Keep the code simple and readable, no clever abstractions.
7. Confidence for questions (later) is calculated from `revision_count`, never stored as a column.
8. Before coding each phase, give the user a short plan with the files you will create.
   After coding, give the user the exact commands to run and test it.
9. If something is not covered by the user's prompt, choose the simplest option and
   write the choice in `docs/decisions.md`.
