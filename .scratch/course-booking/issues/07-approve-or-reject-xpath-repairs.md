# 07: Approve or reject XPath repairs

**What to build:** The configured approver can approve or reject a repair in GitHub, with approved selectors persisted and eligible affected work safely retried.

**Blocked by:** 03: Schedule weekly course occurrences; 06: Propose safe XPath repairs.

**Status:** ready-for-agent

- [ ] Only an explicit approval comment from the configured authorized GitHub user applies a proposal; other users' comments cannot approve it.
- [ ] An approved XPath is stored persistently in a table separate from course details; the existing selector remains in use until approval.
- [ ] Eligible work retries from the beginning with a fresh duplicate check; disabled entries are skipped.
- [ ] Approval after an occurrence starts saves the XPath for future runs without retrying that occurrence.
- [ ] Rejection leaves the selector unchanged and flags affected work for manual attention without an indefinite proposal loop.
- [ ] Automated tests cover authorized and unauthorized approval, rejection, late approval and paused entries.
