# 01: Manually book a simulated course

**What to build:** A participant's active weekly course can be loaded from a separate PostgreSQL database and booked through a manual run against a simulated website. Keep database access and booking workflow in their respective slices, and make the path runnable locally in Docker.

**Blocked by:** None (can start immediately).

**Status:** resolved

- [x] A plan entry captures participant, course name, weekday, first occurrence date, start time, location and registration-active state.
- [x] A manual run finds an exact matching occurrence, selects the participant and reports success only after confirmation on the simulated website.
- [x] Database migrations create new application tables without modifying or deleting existing tables; local tests use a separate database and fake data.
- [x] The database slice owns persistence; the workflow slice owns booking decisions.
- [x] Automated tests exercise the path and its failure cases without real bookings; the local Docker setup supports running it.
