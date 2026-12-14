# 05: Report booking outcomes and failures

**What to build:** Booking outcomes and failures are visible through privacy-safe GitHub issues, with explicit logging when GitHub is unavailable.

**Blocked by:** 01: Manually book a simulated course.

**Status:** ready-for-agent

- [ ] Booking and waiting-list outcomes and failures create GitHub issues using non-identifying references and excluding participant names, credentials and sensitive page content.
- [ ] The first successful filtered search missing the configured course name creates a notification; repeats for the same occurrence are suppressed and no similar course is booked.
- [ ] GitHub, website and database failures are surfaced explicitly; an unavailable GitHub service produces an explicit container log error.
- [ ] Automated tests use fake data and simulated services.
