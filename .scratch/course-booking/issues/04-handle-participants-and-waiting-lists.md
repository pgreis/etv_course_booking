# 04: Handle both participants and waiting lists

**What to build:** Each participant's course occurrence is handled independently on the shared account, including existing registrations and full courses.

**Blocked by:** 02: Book a Clubity course manually.

**Status:** ready-for-agent

- [ ] The workflow checks the selected participant's existing booking or waiting-list entry before acting, and does not create duplicates.
- [ ] A full course results in a waiting-list attempt; a confirmed waiting-list entry is treated as handled and subsequent promotion is left to the website.
- [ ] A booking or waiting-list entry for one participant does not prevent processing the other participant for the same occurrence.
- [ ] Success requires explicit confirmation or an account entry; simulated tests cover different outcomes for the two participants.
