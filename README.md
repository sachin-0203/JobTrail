# Job Tracker

A job seeker pastes a job post as text or a screenshot. The app extracts the details into a table. They can add interview rounds to each application and see those rounds on a timeline.

Later, the app will keep a company-wise interview question bank (difficulty, revision count, and a confidence score calculated from how often a question was revised) and run an AI mock interview from those questions.

## Stack

- Backend: Python, Django, Django REST Framework, MySQL, JWT login (`djangorestframework-simplejwt`)
- Frontend: React with Vite, TailwindCSS, React Router, TanStack Query
- Layout: one repository with `backend/` and `frontend/`
- Config: `.env` locally, `.env.example` in git. Secrets stay out of git.

## Phases

- [ ] Phase 1 — Accounts. JWT login, and every record owned by the signed-in user.
- [ ] Phase 2 — Job posts. Paste text or a screenshot, extract the details, and show applications in a table.
- [ ] Phase 3 — Interview rounds on each application, shown on a timeline.
- [ ] Phase 4 — Company-wise question bank with difficulty, revision count, and confidence calculated from revision count.
- [ ] Phase 5 — AI mock interview based on those questions.

Each phase is built only when it is requested. Setup and run commands will be added with Phase 1.
