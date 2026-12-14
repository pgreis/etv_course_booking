# 02: Book a Clubity course manually

**What to build:** A manual workflow uses the user's supplied XPath-to-step mapping to find and book an exact Clubity course for a selected participant. Do not request or store credentials in the ticket.

**Blocked by:** 01: Manually book a simulated course.

**Status:** ready-for-agent

- [ ] The workflow logs in to the shared account, applies configured filters, matches the specified course name, date, time and location, and selects the participant.
- [ ] Before booking, it checks for an existing booking or waiting-list entry for that participant and does not create a duplicate.
- [ ] Booking succeeds only when the website confirms it or the account shows the corresponding entry.
- [ ] An uncertain result after a booking attempt is surfaced for manual review rather than blindly retried.
- [ ] Credentials are supplied securely; CAPTCHA and additional verification stop the workflow and surface the need for human attention.
- [ ] Website and login failures are explicit, not reported as success.
- [ ] Automated tests use simulated services; a real booking is attempted only with explicit authorization.
