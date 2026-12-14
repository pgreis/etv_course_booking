# 06: Propose safe XPath repairs

**What to build:** A broken Clubity selector stops dependent work and produces a reviewable GitHub repair proposal only when sufficiently safe evidence and an unambiguous candidate are available.

**Blocked by:** 02: Book a Clubity course manually; 05: Report booking outcomes and failures.

**Status:** ready-for-agent

- [ ] Dependent work stops when a selector breaks; unrelated work continues only when it does not depend on that selector.
- [ ] Pydantic AI uses a configurable Hugging Face model, initially Qwen3.5-9B through DeepInfra; availability, structured-output support and proposal quality are verified using sanitized test evidence.
- [ ] Only allowlisted, sanitized, non-sensitive structural evidence is sent to the model; insufficient or unsafe evidence requests human help instead.
- [ ] A proposal is presented only when it matches exactly one plausible element on the relevant page; ambiguous results request human help.
- [ ] One GitHub issue per outstanding broken selector shows the old and proposed XPath without sensitive data; repeated incidents are deduplicated.
- [ ] A proposed selector is never used for booking before approval; a GitHub outage leaves it unchanged and is logged explicitly.
