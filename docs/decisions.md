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

## 2026-12-14, Phase 2: Company is sent as a name and returned as an object
Decision: Requests send "company": "Acme". Responses return {"id", "name"}.
Reason: The form only needs a name, and the service finds or creates the company.

## 2026-12-14, Phase 2: An existing company keeps its spelling
Decision: Typing "acme" when "Acme" exists reuses "Acme".
Reason: The first spelling wins, so one application cannot rename the others.

## 2026-12-14, Phase 2: Companies are never deleted automatically
Decision: Deleting or moving an application leaves its company in place.
Reason: Nothing is lost by surprise, and the name stays in the suggestions.

## 2026-12-14, Phase 2: Company website is stored but not editable
Decision: The API returns it, but no screen or endpoint sets it yet.
Reason: Phase 2 does not give it a place in the form.

## 2026-12-14, Phase 2: Duplicate check runs only on create
Decision: The create response includes possible_duplicate and existing_application_id, which is the
newest match or null.
Reason: The warning is only needed when adding.

## 2026-12-14, Phase 2: Status and work mode values
Decision: Stored as short codes such as in_process, with labels in the frontend.
Reason: Labels can change without a data migration.

## 2026-12-14, Phase 2: Phone and link rules
Decision: Phones allow digits, spaces and + - ( ) . with 7 to 15 digits. Links must be http or https.
Reason: It accepts international numbers and keeps unsafe links out of the page.

## 2026-12-14, Phase 2: Sorting and bad query values
Decision: Empty dates always sort last. An unknown status or ordering value returns a 400 error.
Reason: Rows without a date are never the interesting ones, and mistakes are easy to see.

## 2026-12-14, Phase 2: The application being edited is in the address
Decision: The edit form opens from /applications?edit=<id>.
Reason: The duplicate warning can link straight to it.

## 2026-12-14, Phase 2: No sort control on the page
Decision: The page always shows newest first. Other orders are available through the API.
Reason: The Phase 2 screen does not ask for one.

## 2026-12-14, Phase 2: One command runs both servers
Decision: A root package.json uses concurrently for `npm start`. Its backend script and
first.bat use Windows paths.
Reason: It is one small development dependency, and development happens on Windows.

## 2026-12-14, Phase 3: Deleting a round leaves a gap in the stored order
Decision: The timeline numbers rounds by position. A reorder saves them as 1, 2, 3 again.
Reason: Only the relative order matters, so a delete does not need to rewrite other rounds.

## 2026-12-14, Phase 3: Round order changes only through the reorder endpoint
Decision: POST and PATCH ignore a given order.
Reason: One place checks that the order is complete and valid.

## 2026-12-14, Phase 3: A round time needs a date
Decision: A time without a date is a 400 error. A Scheduled round without a date is allowed, but
it is never upcoming, and the form says so.
Reason: A time alone means nothing, while a date is often agreed later.

## 2026-12-14, Phase 3: Upcoming goes by date, not time
Decision: A round stays upcoming for its whole day. Rounds without a time come last on their day.
Reason: It follows the phase rule and keeps today's interviews visible.

## 2026-12-14, Phase 3: next_round ignores the application status
Decision: Rejected and Withdrawn applications still show their next or latest round in the table.
Reason: Only the upcoming list is meant to skip them.

## 2026-12-14, Phase 3: Typical rounds start as Not scheduled
Decision: They are added after existing rounds and do not change the application status.
Reason: The user decides what has really happened.

## 2026-12-14, Phase 3: Adding and reordering rounds lock the application
Decision: select_for_update on the application row.
Reason: Two requests at once cannot give two rounds the same order.

## 2026-12-14, Phase 3: Clicking a table row opens the application
Decision: Links and buttons in the row keep their own action, and the company name is a real link.
Reason: The link makes the page reachable with a keyboard.

## 2026-12-14, Phase 3: Dashboard cards only show counts
Decision: They do not link to a filtered list.
Reason: The phase does not ask for it.

## 2026-12-14, Phase 3: Round names are unique within an application
Decision: Adding or renaming a round to a name the application already has, in any case, is
a 400 error on the name field. There is no database constraint.
Reason: Two rounds with one name are hard to tell apart, and "Add typical rounds" already
treats them as the same. Rounds saved before this rule stay as they are and can be edited.

## 2026-12-14, Phase 4: Gemini is the first AI provider
Decision: The google-genai SDK with generate_content. The model comes from AI_MODEL.
Reason: It was chosen in .env. generate_content fits a single request with no stored conversation.

## 2026-12-14, Phase 4: jobs/services.py became a package
Decision: The code moved unchanged to jobs/services/__init__.py.
Reason: services/extraction.py and services/providers/ need a folder with that name.

## 2026-12-14, Phase 4: Uploaded images stay in memory
Decision: POST /api/extract uses its own upload handler, and rejects requests over 6 MB before
reading them.
Reason: Django writes uploads over 2.5 MB to a temporary file by default.

## 2026-12-14, Phase 4: Extraction returns stored codes
Decision: work_mode and round results come back as on_site or not_scheduled, not as labels.
Reason: The form can use the values directly.

## 2026-12-14, Phase 4: Dates without a year use the next such date
Decision: The prompt includes today's date. Anything less clear stays empty.
Reason: Job posts often leave out the year, and the user checks every field.

## 2026-12-14, Phase 4: Repeated round names get a number
Decision: A second "Technical" becomes "Technical 2". A time without a date is cleared.
Reason: Round names are unique in an application, and a time needs a date.

## 2026-12-14, Phase 4: No automatic retries of AI calls
Decision: One attempt, up to AI_TIMEOUT_SECONDS. Timeouts are a 504, other failures a 502.
Reason: A retry would make the wait longer than the configured timeout.

## 2026-12-14, Phase 4: Every extract request counts towards the limit
Decision: Failed requests count too. Counts are in memory, like the login limit.
Reason: It is what DRF's throttle does, and it protects the AI quota.

## 2026-12-14, Phase 4: source_text holds only pasted text
Decision: It is blank for screenshots. The detail response has it, the list does not, and no
screen shows it yet.
Reason: Images must not be stored, and the list should stay small.

## 2026-12-14, Phase 4: eval_extraction does not count notes
Decision: Notes are printed but not scored.
Reason: They are free text, so there is no single right answer.
