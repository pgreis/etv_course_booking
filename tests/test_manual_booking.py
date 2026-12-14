import os
import subprocess
import sys
from datetime import date, time
from urllib.request import urlopen

import pytest

from course_booking.database import CoursePlan, PostgresPlans
from course_booking.simulator import simulated_site


def test_manual_run_books_matching_course_for_participant(database_url: str) -> None:
    plans = PostgresPlans(database_url)
    plans.migrate()
    plan_id = plans.create(
        CoursePlan("Alex", "Yoga", 0, date(2030, 1, 7), time(10), "Studio A", True)
    )

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "course_booking",
            "book",
            "--plan-id",
            str(plan_id),
            "--date",
            "2030-01-07",
        ],
        env={**os.environ, "DATABASE_URL": database_url},
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Booking confirmed" in result.stdout


def test_missing_confirmation_is_not_reported_as_success(database_url: str) -> None:
    from course_booking.workflow import run_manual_booking

    plans = PostgresPlans(database_url)
    plans.migrate()
    plan_id = plans.create(
        CoursePlan("Alex", "Yoga", 0, date(2030, 1, 7), time(10), "Studio A", True)
    )

    with simulated_site(confirm_booking=False) as site_url:
        with pytest.raises(ValueError, match="Booking was not confirmed"):
            run_manual_booking(plans, plan_id, date(2030, 1, 7), site_url)


def test_booking_appears_in_simulated_account(database_url: str) -> None:
    from course_booking.workflow import run_manual_booking

    plans = PostgresPlans(database_url)
    plans.migrate()
    plan_id = plans.create(
        CoursePlan("Sam", "Yoga", 0, date(2030, 1, 7), time(10), "Studio A", True)
    )

    with simulated_site() as site_url:
        run_manual_booking(plans, plan_id, date(2030, 1, 7), site_url)
        with urlopen(f"{site_url}/bookings", timeout=5) as response:
            account = response.read().decode("utf-8")

    assert "Sam: Yoga, 2030-01-07, 10:00, Studio A" in account


def test_course_start_time_must_match_exactly(database_url: str) -> None:
    from course_booking.workflow import run_manual_booking

    plans = PostgresPlans(database_url)
    plans.migrate()
    plan_id = plans.create(
        CoursePlan("Alex", "Yoga", 0, date(2030, 1, 7), time(10, 0, 30), "Studio A", True)
    )

    with simulated_site() as site_url:
        with pytest.raises(ValueError, match="exactly one matching course"):
            run_manual_booking(plans, plan_id, date(2030, 1, 7), site_url)


def test_demo_creates_a_plan_and_books_it(database_url: str) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "course_booking", "demo"],
        env={**os.environ, "DATABASE_URL": database_url},
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Booking confirmed" in result.stdout


@pytest.mark.parametrize(
    ("plan", "message"),
    [
        (
            CoursePlan("Alex", "Pilates", 0, date(2030, 1, 7), time(10), "Studio A", True),
            "exactly one matching course",
        ),
        (
            CoursePlan("Alex", "Yoga", 0, date(2030, 1, 7), time(10), "Studio B", True),
            "exactly one matching course",
        ),
        (
            CoursePlan("Alex", "Yoga", 0, date(2030, 1, 7), time(10), "Studio A", False),
            "Registration is paused",
        ),
    ],
)
def test_manual_run_rejects_nonmatching_or_paused_plan(
    database_url: str, plan: CoursePlan, message: str
) -> None:
    from course_booking.workflow import run_manual_booking

    plans = PostgresPlans(database_url)
    plans.migrate()
    plan_id = plans.create(plan)

    with simulated_site() as site_url:
        with pytest.raises(ValueError, match=message):
            run_manual_booking(plans, plan_id, date(2030, 1, 7), site_url)
