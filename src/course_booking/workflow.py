from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from playwright.sync_api import sync_playwright

from course_booking.database import CoursePlan, PostgresPlans


def run_manual_booking(
    plans: PostgresPlans, plan_id: int, occurrence_date: date, site_url: str
) -> None:
    plan = plans.get(plan_id)
    if plan is None:
        raise ValueError("Course plan not found")
    book_simulated_course(plan, occurrence_date, site_url)


def book_simulated_course(plan: CoursePlan, occurrence_date: date, site_url: str) -> None:
    if not plan.is_registration_active:
        raise ValueError("Registration is paused")
    if occurrence_date < plan.first_date or occurrence_date.weekday() != plan.weekday:
        raise ValueError("Date does not match the weekly course")
    starts = datetime.combine(occurrence_date, plan.start_time, ZoneInfo("Europe/Berlin"))
    if starts <= datetime.now(ZoneInfo("Europe/Berlin")):
        raise ValueError("Course occurrence has already started")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(f"{site_url}/courses")
            courses = page.locator("article")
            matches = []
            for course in courses.all():
                course_time = course.get_attribute("data-time")
                if (
                    course.get_attribute("data-name") == plan.course_name
                    and course.get_attribute("data-date") == occurrence_date.isoformat()
                    and course_time is not None
                    and time.fromisoformat(course_time) == plan.start_time
                    and course.get_attribute("data-location") == plan.location
                ):
                    matches.append(course)
            if len(matches) != 1:
                raise ValueError("Expected exactly one matching course")
            matches[0].get_by_role("link").click()
            page.get_by_label("Participant").select_option(label=plan.participant)
            page.get_by_role("button", name="Book").click()
            confirmation = page.get_by_role("status")
            if (
                confirmation.count() != 1
                or confirmation.inner_text() != f"Booking confirmed for {plan.participant}"
            ):
                raise ValueError("Booking was not confirmed")
        finally:
            browser.close()
