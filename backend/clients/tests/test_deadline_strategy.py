"""Unit and API regression tests for deadline reminder Strategy."""
from datetime import date
from django.test import SimpleTestCase
from clients.deadline_strategy import ReminderService, OverdueReminder, DueTodayReminder, FutureReminder


class DeadlineStrategyTests(SimpleTestCase):
    def test_selects_concrete_strategies(self):
        self.assertIsInstance(ReminderService.for_days(-1), OverdueReminder)
        self.assertIsInstance(ReminderService.for_days(0), DueTodayReminder)
        self.assertIsInstance(ReminderService.for_days(3), FutureReminder)

    def test_existing_levels_are_preserved(self):
        service = ReminderService()
        due = date(2026, 12, 7)
        for days, expected in [(-2, "overdue"), (0, "urgent"), (1, "urgent"), (2, "urgent"), (3, "upcoming")]:
            severity, message = service.describe("Sample Grant", due, days)
            self.assertEqual(severity, expected)
            self.assertIn("Sample Grant", message)
