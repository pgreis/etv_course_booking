from datetime import date, time

import psycopg
import pytest

from course_booking.database import CoursePlan, PostgresPlans


def test_saved_weekly_course_can_be_retrieved(database_url: str) -> None:
    plans = PostgresPlans(database_url)
    plans.migrate()
    plan = CoursePlan(
        participant="Alex",
        course_name="Yoga",
        weekday=0,
        first_date=date(2026, 1, 5),
        start_time=time(10, 0),
        location="Studio A",
        is_registration_active=True,
    )

    plan_id = plans.create(plan)

    assert plans.get(plan_id) == plan


def test_migration_preserves_existing_tables(database_url: str) -> None:
    with psycopg.connect(database_url) as connection:
        connection.execute("CREATE TABLE unrelated_data (value TEXT NOT NULL)")
        connection.execute("INSERT INTO unrelated_data VALUES ('keep me')")

    plans = PostgresPlans(database_url)
    plans.migrate()
    plans.migrate()

    with psycopg.connect(database_url) as connection:
        row = connection.execute("SELECT value FROM unrelated_data").fetchone()
    assert row == ("keep me",)


def test_migration_reports_existing_table_name_collision(database_url: str) -> None:
    with psycopg.connect(database_url) as connection:
        connection.execute("CREATE TABLE course_booking_weekly_courses (value TEXT)")
        connection.execute("INSERT INTO course_booking_weekly_courses VALUES ('keep me')")

    with pytest.raises(psycopg.errors.DuplicateTable):
        PostgresPlans(database_url).migrate()

    with psycopg.connect(database_url) as connection:
        row = connection.execute("SELECT value FROM course_booking_weekly_courses").fetchone()
    assert row == ("keep me",)


def test_migration_does_not_modify_an_unrelated_migration_table(database_url: str) -> None:
    with psycopg.connect(database_url) as connection:
        connection.execute("CREATE TABLE course_booking_migrations (version INTEGER PRIMARY KEY)")
        connection.execute("INSERT INTO course_booking_migrations VALUES (42)")

    with pytest.raises(RuntimeError, match="migration table"):
        PostgresPlans(database_url).migrate()

    with psycopg.connect(database_url) as connection:
        rows = connection.execute("SELECT version FROM course_booking_migrations").fetchall()
    assert rows == [(42,)]
