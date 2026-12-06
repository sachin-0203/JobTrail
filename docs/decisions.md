# Decisions

Locked choices for Job Tracker. Change one only by adding a new entry.

## 2026-12-06 — One repository, two folders

`backend/` and `frontend/` live in the same git repository. The API and the UI share one history and stay in separate trees.

## 2026-12-06 — Stack

- API: Django, Django REST Framework, MySQL, JWT via `djangorestframework-simplejwt`.
- UI: React (Vite), TailwindCSS, React Router, TanStack Query.
- Settings come from a `.env` file. `.env.example` is committed. Secret values are not.

## 2026-12-06 — One owner per record

Every persisted record has a user. Every read and write is filtered by `request.user`. Cross-user access is a bug, and each phase includes a test that proves a second user cannot read or change the first user's data.

## 2026-12-06 — Small apps, thin views

Django apps stay separate: `accounts`, then `jobs`, then `questions` and `interviews` when those phases start. Views call service functions. Serializers validate input and return clear errors.

## 2026-12-06 — Confidence is calculated

Question confidence is derived from `revision_count` when questions are built. It is not a database column, so the score cannot drift from the count.

## 2026-12-06 — Build one phase at a time

Phases 1 through 5 ship in order, and only the phase that was asked for. Before coding, list the files. After coding, give the commands to run and test that phase.
