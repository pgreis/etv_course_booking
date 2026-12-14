# Course booking workflow

## Goal

Automatically book weekly Clubity courses for two participants who share one
website account. When a website change breaks an XPath, propose a repair and
require approval through GitHub before using it.

See [GLOSSARY.md](../../GLOSSARY.md) for the domain terminology.

## Course plan and scheduling

- Each participant has an independent weekly plan. A plan entry includes the
  participant name, course name, weekday, first occurrence date, start time,
  location, and an `is_registration_active` flag.
- Entries recur weekly from their first occurrence until disabled. No automatic
  holiday or cancellation detection is required.
- Start the workflow exactly 48 elapsed hours before each course occurrence.
  Course times use `Europe/Berlin`, including daylight-saving changes. Login
  and navigation begin at the opening time, so the booking attempt occurs
  afterwards.
- If the scheduler was offline at the opening time, check upcoming occurrences
  whose booking windows have opened when it restarts. Do not book an occurrence
  that has already started.
- Disabled entries must not trigger booking or waiting-list attempts, including
  when a previously blocked run resumes after an XPath approval.
- Run one active scheduler for a given account. Process simultaneous openings
  sequentially in one browser session to avoid conflicting account actions.
- Support both scheduled execution and manual runs for local testing.

## Booking behavior

For each participant and active occurrence, independently:

1. Log in to the shared Clubity account, apply the configured filters and
   locate the exact course by its configured name, date, time and location.
2. Select the appropriate participant from the course page's dropdown.
3. Check for an existing booking or waiting-list entry before taking action.
   Treat either as handled only for that participant to prevent duplicates.
4. If booking is open and a place is available, book it. If the course is full,
   join its waiting list. Once wait-listed, leave any subsequent promotion to
   the website. One participant's booking or waiting-list status must not
   prevent the other participant from being processed for the same occurrence.
5. Treat the outcome as successful only after an explicit website confirmation
   or a corresponding entry in the account.

Booking opens 48 hours before the occurrence, so no polling for a later opening
is required. If a successful filtered search does not contain the configured
course name, notify on the first absence, suppress repeated notifications for
the same occurrence, and do not book a similar course.

If a booking outcome is uncertain, such as a timeout after clicking Book,
notify for manual review instead of blindly retrying. After a restart, check the
website for an existing booking first; request manual review if the result is
still unclear. Unexpected failures stop the affected work and are reported.
The other participant may still be processed when it is safe; a shared login
or navigation failure can block both.

Courses are covered by the participants' existing subscriptions and require no
additional payment.

## XPath repair and approval

- Seed the workflow with the user's existing XPaths, associated with their
  respective steps. The user will provide them without credentials, cookies or
  tokens.
- When a selector breaks, stop work that depends on it. Other occurrences may
  continue only if their flows do not depend on the broken selector.
- Use Pydantic AI with Hugging Face Inference Providers to propose a replacement.
  Start with `Qwen/Qwen3.5-9B` via DeepInfra, keeping the model configurable.
  Verify provider availability, structured-output support and proposal quality
  during implementation.
- Send only allowlisted, sanitized, non-sensitive structural evidence to the
  model. Never send names, credentials, cookies, tokens or page text that could
  identify a person. If evidence cannot be safely sanitized or is insufficient,
  stop and request human help instead.
- Check that a proposed XPath matches exactly one plausible element on the
  relevant page. If it is ambiguous, ask for human help rather than guessing.
  Never use a proposed XPath for booking before approval.
- Create one GitHub issue per outstanding broken selector, showing the old and
  proposed XPath without sensitive data. Deduplicate repeated incidents.
- Only an explicit approval comment from the configured authorized GitHub user
  may authorize a replacement. Persist the approved XPath in the database, then
  retry affected work from the beginning with a fresh duplicate check.
- If approval arrives after an occurrence has started, save the replacement for
  future runs but do not retry that occurrence. If the entry was disabled while
  approval was pending, skip it.
- Rejection leaves the selector unchanged and flags affected work for manual
  attention. Do not generate proposals indefinitely.
- If GitHub is unavailable, leave the selector unchanged, stop affected work
  and log an explicit error. Never apply a proposal automatically.

## Architecture and operations

- The **database slice** owns database connectivity, migrations and data-access
  operations. It exposes a small interface to the workflow and contains no
  booking decisions.
- The **booking workflow slice** owns scheduling, Clubity automation, booking
  decisions and XPath repair, using the database slice for persistence.
- Deploy with Docker. The container runs the scheduler continuously; GitHub
  provides notifications and approvals rather than executing booking runs.
- Use the existing Neon PostgreSQL database for deployment. Create new tables
  for course details and XPaths without changing or deleting existing tables.
  Use a separate database for local tests.
- Manage weekly plan entries directly in the database for the first version;
  no administration UI is required.
- Report bookings, waiting-list outcomes and failures through GitHub issues.
  Issues must omit participant names, credentials and sensitive page content,
  using non-identifying references instead. GitHub notification delivery
  depends on repository notification settings.
- Surface service outages and failures explicitly. If GitHub itself is
  unavailable, report the failure in container logs.
- If login requires a CAPTCHA or additional verification, stop and notify the
  user; do not bypass the challenge.

## Verification

Use fake course data and a simulated website for automated tests. Cover:

- Weekly occurrence calculation, 48-hour timing across daylight-saving changes,
  missed starts, disabled entries and simultaneous openings.
- Exact course matching, missing-course notifications, participant selection,
  existing bookings, successful bookings and waiting-list handling, including
  different outcomes for the two participants in the same occurrence.
- Uncertain outcomes, restart recovery, participant-specific failures and
  shared failures.
- Safe evidence handling, ambiguous proposals, authorized and unauthorized
  approval, rejection, issue deduplication and late approval.
- Database persistence across restarts, separate course and XPath storage,
  and explicit handling of GitHub, Neon, login and website failures.

Real bookings require an explicitly authorized manual check.

## Inputs needed before deployment

- The existing XPath-to-step mapping and any required filter values.
- A GitHub repository and the authorized approver's GitHub username.
- Securely configured Clubity, Neon, GitHub and Hugging Face credentials.
- Confirmation of model/provider availability, pricing and suitability using
  sanitized test evidence.
