# Course booking

Ticket 01 provides a manual booking demonstration against a simulated website
and a local PostgreSQL database. It cannot book a real Clubity course.

## Run the demonstration

Start Docker Desktop, then run:

```powershell
docker compose run --rm app
```

The command creates a sample plan, starts a local simulated site, and prints
`Booking confirmed` only when the site confirms the selected participant. The
sample is Yoga at Studio A on 2030-01-07 at 10:00 for Alex. Data is stored in
the local Docker volume; it is not connected to Neon.

To book an existing plan on the simulated site, use its database ID:

```powershell
docker compose run --rm app book --plan-id 1 --date 2030-01-07
```

Only the sample simulated course and participants Alex and Sam are available.
This first slice does not yet include scheduling, real-site automation,
waiting lists, GitHub notifications, or XPath repair.

## Tests and type checking

Docker initializes a separate local test database. Tests create an isolated
schema in that database and remove it afterwards. Never point
`TEST_DATABASE_URL` at a production database.

```powershell
docker compose run --rm --entrypoint python app -m pytest -q
docker compose run --rm --entrypoint python app -m mypy --strict src
```

Stop the local services with `docker compose down`. The named database volume is
preserved.
