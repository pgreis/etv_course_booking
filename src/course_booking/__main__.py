import argparse
import os
import sys
from datetime import date, time

import psycopg
from playwright.sync_api import Error as PlaywrightError

from course_booking.database import CoursePlan, PostgresPlans
from course_booking.simulator import simulated_site
from course_booking.workflow import run_manual_booking


def main() -> int:
    parser = argparse.ArgumentParser(description="Book a course on the simulated site")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="Create and book a sample course")
    book = commands.add_parser("book", help="Book an existing course plan")
    book.add_argument("--plan-id", type=int, required=True)
    book.add_argument("--date", type=date.fromisoformat, required=True)
    args = parser.parse_args()

    try:
        database_url = os.environ["DATABASE_URL"]
        plans = PostgresPlans(database_url)
        if args.command == "demo":
            plans.migrate()
            plan_id = plans.create(
                CoursePlan("Alex", "Yoga", 0, date(2030, 1, 7), time(10), "Studio A", True)
            )
            occurrence_date = date(2030, 1, 7)
        else:
            plan_id = args.plan_id
            occurrence_date = args.date
        with simulated_site() as site_url:
            run_manual_booking(plans, plan_id, occurrence_date, site_url)
    except (KeyError, ValueError, OSError, psycopg.Error, PlaywrightError) as error:
        print(f"Booking failed: {error}", file=sys.stderr)
        return 1
    print("Booking confirmed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
