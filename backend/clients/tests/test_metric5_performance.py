"""
Metric 5 / Test 5: Application Page Load Performance (TC-40, TC-45, NFR1 TC-30).

These tests time the API calls each primary page makes, using a realistic
amount of data. The browser side of page load is measured separately with
frontend/scripts/measure-load.mjs.
"""

import time

from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APITestCase

from clients.models import ClientProfile, GrantDraft, ReportingRequirement

from .helpers import PAGE_LOAD_LIMIT_SECONDS, in_days, profile_payload, report_metric

CLIENTS = 25
GRANTS_PER_CLIENT = 12
REQUIREMENTS_PER_AWARDED_GRANT = 3
RUNS_PER_ENDPOINT = 5


class PageLoadPerformanceTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        statuses = [choice for choice, _label in GrantDraft.STATUS_CHOICES]
        clients = ClientProfile.objects.bulk_create(
            [ClientProfile(**profile_payload(organization_name=f"Org {i:02d}")) for i in range(CLIENTS)]
        )
        grants = []
        for client in clients:
            for j in range(GRANTS_PER_CLIENT):
                grants.append(
                    GrantDraft(
                        client=client,
                        grant_title=f"{client.organization_name} grant {j}",
                        problem_statement="Need " * 100,
                        goals="Goals " * 50,
                        target_population="Residents",
                        planned_activities="Activities " * 50,
                        budget_summary="$10,000",
                        evaluation_plan="Surveys",
                        deadline=in_days(j * 5 - 10),
                        status=statuses[j % len(statuses)],
                    )
                )
        grants = GrantDraft.objects.bulk_create(grants)
        requirements = [
            ReportingRequirement(grant=grant, title=f"Report {k}", due_date=in_days(k * 15))
            for grant in grants
            if grant.status == GrantDraft.STATUS_AWARDED
            for k in range(REQUIREMENTS_PER_AWARDED_GRANT)
        ]
        ReportingRequirement.objects.bulk_create(requirements)
        cls.first_client_id = clients[0].id

    def primary_page_requests(self):
        """The API calls made by the Home, Deadlines and Reporting pages."""
        return {
            "home": ["/api/clients/", f"/api/grants/?client={self.first_client_id}", "/api/reminders/"],
            "deadlines": ["/api/grants/upcoming/?include_overdue=true", "/api/reminders/"],
            "reporting": ["/api/grants/?status=awarded", "/api/reporting/"],
        }

    def test_metric_primary_pages_respond_within_three_seconds(self):
        successful_loads = 0
        total_load_tests = 0

        for page, urls in self.primary_page_requests().items():
            for _run in range(RUNS_PER_ENDPOINT):
                total_load_tests += 1
                start_time = time.perf_counter()
                responses = [self.client.get(url) for url in urls]
                load_time = time.perf_counter() - start_time

                if all(r.status_code == 200 for r in responses) and load_time <= PAGE_LOAD_LIMIT_SECONDS:
                    successful_loads += 1

        report_metric(self, "page_load_success_rate", successful_loads, total_load_tests)

    def test_list_endpoints_use_a_fixed_number_of_queries(self):
        """Guards against N+1 queries, which would slow pages as data grows."""
        for page, urls in self.primary_page_requests().items():
            for url in urls:
                with self.subTest(url=url):
                    with CaptureQueriesContext(connection) as queries:
                        response = self.client.get(url)
                    self.assertEqual(response.status_code, 200)
                    self.assertLessEqual(len(queries), 3, f"{url} ran {len(queries)} queries")
