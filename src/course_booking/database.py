from dataclasses import dataclass
from datetime import date, time

import psycopg
from psycopg.rows import class_row


@dataclass(frozen=True)
class CoursePlan:
    participant: str
    course_name: str
    weekday: int
    first_date: date
    start_time: time
    location: str
    is_registration_active: bool


class PostgresPlans:
    def __init__(self, database_url: str) -> None:
        self._database_url = database_url

    def migrate(self) -> None:
        with psycopg.connect(self._database_url) as connection:
            table = connection.execute(
                """
                SELECT to_regclass(format('%%I.%%I', current_schema(), %s::text))
                """,
                ("course_booking_migrations",),
            ).fetchone()
            if table is None:
                raise RuntimeError("Could not inspect the migration table")
            if table[0] is None:
                connection.execute(
                    """
                    CREATE TABLE course_booking_migrations (
                        version INTEGER PRIMARY KEY
                    )
                    """
                )
                connection.execute(
                    """
                    COMMENT ON TABLE course_booking_migrations
                    IS 'etv-course-booking migrations'
                    """
                )
            else:
                marker = connection.execute(
                    """
                    SELECT obj_description(
                        to_regclass(format('%%I.%%I', current_schema(), %s::text)), 'pg_class'
                    )
                    """,
                    ("course_booking_migrations",),
                ).fetchone()
                if marker is None or marker[0] != "etv-course-booking migrations":
                    raise RuntimeError("Existing migration table is not owned by this application")
            applied = connection.execute(
                """
                INSERT INTO course_booking_migrations (version) VALUES (1)
                ON CONFLICT DO NOTHING RETURNING version
                """
            ).fetchone()
            if applied is None:
                return
            connection.execute(
                """
                CREATE TABLE course_booking_weekly_courses (
                    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    participant TEXT NOT NULL,
                    course_name TEXT NOT NULL,
                    weekday SMALLINT NOT NULL CHECK (weekday BETWEEN 0 AND 6),
                    first_date DATE NOT NULL,
                    start_time TIME NOT NULL,
                    location TEXT NOT NULL,
                    is_registration_active BOOLEAN NOT NULL
                )
                """
            )

    def create(self, plan: CoursePlan) -> int:
        with psycopg.connect(self._database_url) as connection:
            row = connection.execute(
                """
                INSERT INTO course_booking_weekly_courses
                    (participant, course_name, weekday, first_date, start_time,
                     location, is_registration_active)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    plan.participant,
                    plan.course_name,
                    plan.weekday,
                    plan.first_date,
                    plan.start_time,
                    plan.location,
                    plan.is_registration_active,
                ),
            ).fetchone()
            if row is None:
                raise RuntimeError("The course plan was not saved")
            return int(row[0])

    def get(self, plan_id: int) -> CoursePlan | None:
        with psycopg.connect(self._database_url, row_factory=class_row(CoursePlan)) as connection:
            return connection.execute(
                """
                SELECT participant, course_name, weekday, first_date, start_time,
                       location, is_registration_active
                FROM course_booking_weekly_courses WHERE id = %s
                """,
                (plan_id,),
            ).fetchone()
