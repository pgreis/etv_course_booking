# 03: Schedule weekly course occurrences

**What to build:** The Docker-hosted workflow automatically starts active weekly course occurrences at their 48-hour booking opening, while retaining manual execution.

**Blocked by:** 01: Manually book a simulated course.

**Status:** ready-for-agent

- [ ] Occurrences recur weekly from their configured first date, using Europe/Berlin local times; triggers are 48 elapsed hours before each occurrence, including daylight-saving transitions.
- [ ] On restart, upcoming occurrences with already-open booking windows are checked; occurrences that have started and disabled entries are skipped.
- [ ] One active scheduler handles a given account, and simultaneous openings run sequentially in one browser session.
- [ ] The scheduler runs continuously in Docker; tests cover timing, missed starts, disabled entries and simultaneous openings.
