# 08: Recover safely from uncertain outcomes

**What to build:** Interrupted or uncertain booking attempts are reconciled safely, with manual review when the website cannot establish the result.

**Blocked by:** 03: Schedule weekly course occurrences; 04: Handle both participants and waiting lists; 05: Report booking outcomes and failures.

**Status:** ready-for-agent

- [ ] A timeout or other uncertain result after a booking attempt is reported for manual review rather than blindly retried.
- [ ] After a restart, the workflow checks the website for an existing booking before acting again; an unclear result remains a manual-review case.
- [ ] A participant-specific failure does not stop the other participant when continuing is safe; a shared login or navigation failure can block both.
- [ ] Simulated tests cover interruptions, duplicate prevention, uncertain results and independent versus shared failures.
