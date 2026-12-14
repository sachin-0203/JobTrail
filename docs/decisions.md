# Decisions

Choices made where the requirements did not specify an answer. Newest entries go last.

Format for each entry:

    ## YYYY-MM-DD, Phase N: short title
    Decision: what was chosen.
    Reason: why it was the simplest option.

## 2026-12-14, Phase 1: Python 3.14 and Django 5.2 LTS
Decision: Python 3.14 for development, Django pinned to 5.2.x.
Reason: Django 5.2 is a long-term support release (until April 2028) and upgrades directly to the
next one, 6.2. Python 3.14 is supported until 2030.

## 2026-12-14, Phase 1: React Router 7 and Vitest 4
Decision: One major version behind the newest releases.
Reason: The newest ones need Node 22 or later. These run on Node 20 and on newer versions.

## 2026-12-14, Phase 1: Emails are stored in lowercase
Decision: Lowercased on save, with a case-insensitive unique constraint in the database.
Reason: The constraint protects against duplicates even if code skips the serializer.

## 2026-12-14, Phase 1: Registering also logs the user in
Decision: Register returns the same response as login.
Reason: The user does not have to type the password twice.

## 2026-12-14, Phase 1: Logout needs only the refresh cookie
Decision: No access token is required.
Reason: Logout still works after the access token has expired.

## 2026-12-14, Phase 1: Refreshes run one at a time
Decision: The frontend shares one refresh per tab and uses a browser lock across tabs.
Reason: Each refresh token works once, so overlapping refreshes would log a tab out.

## 2026-12-14, Phase 1: Login limit details
Decision: Every attempt counts, including successful ones. Forwarded-IP headers are ignored
unless NUM_PROXIES is set. Counts use Django's in-memory cache.
Reason: No extra service is needed. Behind a production proxy, set NUM_PROXIES. With several
server processes, configure a shared cache.

## 2026-12-14, Phase 1: Only a rejected refresh ends the session
Decision: If the refresh gets a 401, the user goes to Login. If the server is down, an error is shown.
Reason: A short outage should not log people out.

## 2026-12-14, Phase 1: Plain JavaScript, no Django admin
Decision: No TypeScript, and the admin site is not installed.
Reason: Nothing in this phase needs them.

## 2026-12-14, Phase 1: Vitest for frontend tests
Decision: One extra development dependency.
Reason: It shares the Vite setup and tests the refresh and retry logic.
