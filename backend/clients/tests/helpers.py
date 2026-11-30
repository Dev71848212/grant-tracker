"""Shared fixtures and the metric calculator used by the metric tests."""

from datetime import timedelta

from django.utils import timezone

from clients.models import ClientProfile, GrantDraft

# Targets from the Jira metric tickets (TC-36 to TC-40). The tickets list
# different numbers (95%, 99% and 100%), so the tests use the strictest one.
METRIC_TARGETS = {
    "draft_save_success_rate": 100.0,          # TC-36 / TC-41
    "deadline_tracking_accuracy": 100.0,       # TC-37 / TC-42
    "status_tracking_accuracy": 100.0,         # TC-38 / TC-43
    "reporting_completion_accuracy": 100.0,    # TC-39 / TC-44
    "page_load_success_rate": 100.0,           # TC-40 / TC-45
}

PAGE_LOAD_LIMIT_SECONDS = 3.0                  # NFR1 / TC-30


def today():
    return timezone.localdate()


def in_days(days):
    return today() + timedelta(days=days)


def calculate_rate(successes, attempts):
    """(successes / attempts) * 100, as written in the metric pseudocode."""
    if attempts == 0:
        raise ValueError("A metric needs at least one attempt.")
    return (successes / attempts) * 100


def report_metric(testcase, name, successes, attempts):
    rate = calculate_rate(successes, attempts)
    target = METRIC_TARGETS[name]
    print(f"\n[METRIC] {name}: {successes}/{attempts} = {rate:.1f}% (target {target:.0f}%)")
    testcase.assertGreaterEqual(
        rate, target, f"{name} was {rate:.1f}%, below the {target:.0f}% target"
    )
    return rate


def profile_payload(**overrides):
    data = {
        "organization_name": "Detroit Youth Foundation",
        "organization_type": "youth",
        "mission": "Support young people in Detroit through mentoring.",
        "target_population": "Detroit students aged 12 to 18",
        "contact_name": "Jordan Smith",
        "contact_email": "jordan@example.org",
    }
    data.update(overrides)
    return data


def make_client(**overrides):
    return ClientProfile.objects.create(**profile_payload(**overrides))


def grant_payload(client_id, **overrides):
    data = {
        "client": client_id,
        "grant_title": "After-School STEM Program",
        "problem_statement": "Students lack access to STEM programs after school.",
        "goals": "Serve 60 students and raise STEM interest by 25%.",
        "target_population": "Middle school students",
        "planned_activities": "Weekly robotics and coding workshops.",
        "budget_summary": "$25,000 for staff, equipment and supplies.",
        "evaluation_plan": "Pre and post surveys plus attendance tracking.",
    }
    data.update(overrides)
    return data


def make_grant(client, **overrides):
    data = grant_payload(client.id, **overrides)
    data.pop("client")
    return GrantDraft.objects.create(client=client, **data)
